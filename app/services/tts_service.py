"""
Leitura em voz alta das aulas (TTS gratuito).

Usa `edge-tts`: as vozes neurais do Edge, sem chave de API e sem custo. O áudio
é gerado uma vez e guardado em `data/audio/` com hash do texto, então a segunda
escuta é instantânea.

Decisão de produto: **código não é lido**. Blocos ``` são removidos antes da
síntese, e seções que ficam vazias por causa disso (a de código comentado, por
exemplo) também saem — ouvir `def`, chaves e indentação não ajuda ninguém.
"""
import asyncio
import hashlib
import json
import os
import re
import threading
import uuid
from datetime import datetime
from pathlib import Path

import edge_tts

from app.config import settings

# Vozes do edge-tts. Nome curto -> nome técnico.
VOZES = {
    # Português (trilhas de DS e IA)
    "francisca": "pt-BR-FranciscaNeural",
    "antonio": "pt-BR-AntonioNeural",
    "thalita": "pt-BR-ThalitaMultilingualNeural",
    # Inglês técnico: doc, erro e prompt são material em inglês; voz pt-BR
    # lendo inglês soa errado e atrapalha justamente o que o aluno treina.
    "aria": "en-US-AriaNeural",
    "guy": "en-US-GuyNeural",
    "sonia": "en-GB-SoniaNeural",
}
VOZ_PADRAO = "francisca"

# Trilha -> voz padrão quando o pedido não diz qual usar.
VOZ_POR_CURSO = {"technical-english": "aria"}

# Uma aula inteira tem ~6 mil caracteres. O teto protege o servidor de um
# pedido abusivo sem atrapalhar o uso normal.
LIMITE_CARACTERES = 20000

AUDIO_DIR = Path(os.path.dirname(settings.CHROMA_PATH)) / "audio"

_RE_BLOCO_CODIGO = re.compile(r"```.*?```", re.DOTALL)
_RE_BLOCO_INDENTADO = re.compile(r"^(?: {4}|\t)\S.*(?:\n(?: {4}|\t).*)*", re.MULTILINE)
_RE_LINK = re.compile(r"\[([^\]]+)\]\([^)]+\)")
_RE_INLINE_CODE = re.compile(r"`([^`]*)`")
_RE_EMOJI = re.compile(
    "["
    "\U0001F000-\U0001FAFF"  # pictogramas, emoji, bandeiras
    "\U00002600-\U000027BF"  # símbolos diversos
    "\U0001F1E6-\U0001F1FF"  # bandeiras regionais
    "\uFE0F\u200D\u20E3"     # seletor de variação, ZWJ, keycap
    "\u2190-\u21FF"          # setas
    "\u2500-\u257F"          # desenho de caixas
    "]+"
)
_RE_CABECALHO = re.compile(r"^\s{0,3}#{1,6}\s*", re.MULTILINE)
_RE_ENFASE = re.compile(r"\*\*|__|(?<!\w)\*|(?<!\w)_|(?<!\w)(?<!\d)-(?!\d)")
_RE_MARCADOR = re.compile(r"^\s*[-*+]\s+", re.MULTILINE)
_RE_NUMERO = re.compile(r"^\s*\d+[.)]\s+", re.MULTILINE)
_RE_SEPARADOR = re.compile(r"^\s*[-=_|:\s]{3,}\s*$", re.MULTILINE)
_RE_ESPACOS = re.compile(r"[ \t]{2,}")
_RE_LINHAS = re.compile(r"\n{3,}")


def _limpar_marcacao(texto: str) -> str:
    """Remove marcação markdown e devolve texto falável."""
    texto = _RE_LINK.sub(r"\1", texto)
    texto = _RE_INLINE_CODE.sub(r"\1", texto)
    texto = _RE_EMOJI.sub("", texto)
    texto = _RE_CABECALHO.sub("", texto)
    texto = _RE_MARCADOR.sub("", texto)
    texto = _RE_NUMERO.sub("", texto)
    texto = _RE_SEPARADOR.sub("", texto)
    texto = _RE_ENFASE.sub("", texto)
    texto = _RE_ESPACOS.sub(" ", texto)
    texto = _RE_LINHAS.sub("\n\n", texto)
    # Linha que sobra só com pontuação não é fala.
    linhas = [l.strip() for l in texto.splitlines()]
    linhas = [l for l in linhas if re.search(r"[A-Za-zÀ-ÿ0-9]", l)]
    return "\n".join(linhas).strip()


def normalizar_voz(voz: str | None) -> str:
    """Aceita nome curto ou técnico; qualquer outra coisa cai na voz padrão."""
    if not voz:
        return VOZ_PADRAO
    curto = voz.strip().lower()
    if curto in VOZES:
        return curto
    for chave, tecnico in VOZES.items():
        if tecnico.lower() == curto:
            return chave
    return VOZ_PADRAO


def voz_do_curso(voz: str | None, curso: str | None = None) -> str:
    """Voz pedida; sem pedido, usa o idioma da trilha (inglês -> en-US)."""
    if voz:
        return normalizar_voz(voz)
    return VOZ_POR_CURSO.get(curso or "", VOZ_PADRAO)


def lesson_to_speech_text(markdown: str) -> str:
    """
    Converte o markdown da aula em texto para narração.

    - remove blocos de código e trechos indentados (código)
    - descarta seções que ficaram sem conteúdo falável
    - corta no limite de caracteres
    """
    bruto = _RE_BLOCO_CODIGO.sub("\n", markdown or "")
    bruto = _RE_BLOCO_INDENTADO.sub("\n", bruto)

    # Divide por seções de nível 2 para poder descartar as que só tinham código.
    partes = re.split(r"(?m)^(?=##\s)", bruto)
    falaveis = []
    for parte in partes:
        limpa = _limpar_marcacao(parte)
        if len(re.sub(r"\W", "", limpa)) < 12:
            continue
        falaveis.append(limpa)

    texto = "\n\n".join(falaveis).strip()
    return texto[:LIMITE_CARACTERES]


def chave_cache(texto: str, voz: str) -> str:
    """Hash estável do texto + voz: mesma aula, mesmo arquivo."""
    return hashlib.sha256(f"{VOZES[normalizar_voz(voz)]}:{texto}".encode()).hexdigest()[:24]


def caminho_cache(texto: str, voz: str) -> Path:
    return AUDIO_DIR / f"{chave_cache(texto, voz)}.mp3"


def _caminho_temporario(destino: Path) -> Path:
    # Nome fixo por cache: o leitor de streaming precisa saber onde ler.
    return destino.with_name(f"{destino.stem}.part")


async def _gerar(texto: str, voz: str, destino: Path) -> None:
    """
    Gera o MP3 inteiro, escrevendo no `.part` conforme o áudio chega.

    A troca para o nome final só acontece no fim: se o processo cair no meio,
    ninguém toca um arquivo truncado. Em compensação, quem estiver lendo o
    `.part` (streaming) acompanha a geração em tempo real.
    """
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    temporario = _caminho_temporario(destino)
    try:
        comunicador = edge_tts.Communicate(texto, VOZES[voz])
        await comunicador.save(str(temporario))
        if temporario.stat().st_size <= 1024:
            raise RuntimeError("áudio vazio")
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)
    # Cada narração nova pode estourar o limite: poda o mais antigo agora, não
    # quando o disco já encheu.
    try:
        limpar_cache(limite_atual())
    except Exception:
        pass


# Geração em andamento por chave de cache. Serve para dois cliques seguidos (ou
# pré-geração + play) não gerarem o mesmo áudio duas vezes.
_TAREFAS: dict[str, "asyncio.Task[None]"] = {}


def _garantir_tarefa(texto: str, voz: str, destino: Path) -> "asyncio.Task[None]":
    chave = destino.stem
    tarefa = _TAREFAS.get(chave)
    if tarefa is None or tarefa.done():
        tarefa = asyncio.create_task(_gerar(texto, voz, destino))
        _TAREFAS[chave] = tarefa
        tarefa.add_done_callback(lambda _t: _TAREFAS.pop(chave, None))
    return tarefa


async def preparar_audio(texto: str, voz: str | None = None) -> Path:
    """
    Garante o MP3 no cache e devolve o caminho.

    A geração roda em tarefa própria e sobrevive à queda do cliente: se o
    navegador fechar no meio, o áudio termina de ser gerado e o próximo clique
    já encontra o arquivo pronto. É o que permite pré-gerar quando a aula abre.
    """
    voz = normalizar_voz(voz)
    destino = caminho_cache(texto, voz)
    if destino.exists() and destino.stat().st_size > 1024:
        return destino

    # shield: cancelar o pedido HTTP não cancela a geração
    await asyncio.shield(_garantir_tarefa(texto, voz, destino))
    return destino


async def stream_audio(texto: str, voz: str | None = None):
    """
    Entrega o MP3 enquanto ele é gerado.

    O aluno não espera os ~40 s de síntese: o som começa assim que os primeiros
    pedaços chegam. A geração continua em tarefa própria mesmo se o cliente
    desconectar, então o arquivo fica no cache para a próxima escuta.
    """
    voz = normalizar_voz(voz)
    destino = caminho_cache(texto, voz)

    if destino.exists() and destino.stat().st_size > 1024:
        with open(destino, "rb") as arquivo:
            while pedaco := arquivo.read(64 * 1024):
                yield pedaco
        return

    tarefa = _garantir_tarefa(texto, voz, destino)
    temporario = _caminho_temporario(destino)
    posicao = 0

    while True:
        origem = destino if destino.exists() else temporario
        if origem.exists():
            with open(origem, "rb") as arquivo:
                arquivo.seek(posicao)
                pedaco = arquivo.read()
                posicao = arquivo.tell()
            if pedaco:
                yield pedaco

        if tarefa.done():
            break
        await asyncio.sleep(0.15)

    origem = destino if destino.exists() else temporario
    if origem.exists():
        with open(origem, "rb") as arquivo:
            arquivo.seek(posicao)
            pedaco = arquivo.read()
        if pedaco:
            yield pedaco

    if not destino.exists():
        # Falhou: deixa a exceção subir para o cliente em vez de entregar áudio vazio.
        tarefa.result()


def gerar_em_segundo_plano(texto: str, voz: str | None = None) -> None:
    """Dispara a geração sem esperar (chamado ao abrir a aula)."""
    voz = normalizar_voz(voz)
    destino = caminho_cache(texto, voz)
    if destino.exists() and destino.stat().st_size > 1024:
        return
    if destino.stem in _TAREFAS:
        return
    _garantir_tarefa(texto, voz, destino)


def audio_pronto(texto: str, voz: str | None = None) -> bool:
    destino = caminho_cache(texto, normalizar_voz(voz))
    return destino.exists() and destino.stat().st_size > 1024


def limpar_cache(max_mb: int = 300) -> int:
    """Apaga os áudios mais antigos quando o cache passa do limite."""
    if not AUDIO_DIR.exists():
        return 0
    arquivos = sorted(
        (p for p in AUDIO_DIR.glob("*.mp3")),
        key=lambda p: p.stat().st_mtime,
    )
    total = sum(p.stat().st_size for p in arquivos)
    removidos = 0
    for arquivo in arquivos:
        if total <= max_mb * 1024 * 1024:
            break
        total -= arquivo.stat().st_size
        arquivo.unlink(missing_ok=True)
        _esquecer(arquivo.stem)
        removidos += 1
    return removidos


# ---------------------------------------------------------------------------
# Gestão do cache: índice, limite e remoção
# ---------------------------------------------------------------------------
# Os arquivos têm nome de hash. Sem um índice, o painel mostraria
# "9a2735...mp3" e o aluno não saberia o que está apagando. O índice guarda
# rótulo (tópico), voz, trilha e data, além do limite escolhido.

_LOCK = threading.Lock()


def _indice_path() -> Path:
    # Função, não constante: os testes trocam AUDIO_DIR por um diretório temporário.
    return AUDIO_DIR / "index.json"


def _ler_indice() -> dict:
    try:
        dados = json.loads(_indice_path().read_text(encoding="utf-8"))
        return dados if isinstance(dados, dict) else {}
    except Exception:
        return {}


def _gravar_indice(dados: dict) -> None:
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    caminho = _indice_path()
    temporario = caminho.with_suffix(".tmp")
    temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    temporario.replace(caminho)


def _esquecer(chave: str) -> None:
    """Remove a entrada do índice (o arquivo é apagado por quem chamou)."""
    with _LOCK:
        dados = _ler_indice()
        audios = dados.get("audios", {})
        if chave in audios:
            del audios[chave]
            dados["audios"] = audios
            _gravar_indice(dados)


def registrar_audio(texto: str, voz: str | None, rotulo: str, curso: str | None = None) -> None:
    """
    Associa o áudio ao tópico que o gerou. Chamado no pedido de narração, antes
    de o arquivo existir; o tamanho é lido do disco na hora de listar.
    """
    chave = chave_cache(texto, voz or VOZ_PADRAO)
    with _LOCK:
        dados = _ler_indice()
        audios = dados.get("audios", {})
        audios[chave] = {
            "rotulo": (rotulo or "Aula").strip()[:160],
            "curso": curso or "",
            "voz": normalizar_voz(voz),
            "criado_em": datetime.now().isoformat(timespec="seconds"),
        }
        dados["audios"] = audios
        _gravar_indice(dados)


def limite_atual() -> int:
    """Limite em MB: o escolhido no painel ou o padrão do .env."""
    try:
        valor = int(_ler_indice().get("limite_mb", 0))
        if valor >= 50:
            return valor
    except Exception:
        pass
    return settings.AUDIO_CACHE_MB


def definir_limite(limite_mb: int) -> int:
    limite = max(50, min(int(limite_mb), 20000))
    with _LOCK:
        dados = _ler_indice()
        dados["limite_mb"] = limite
        _gravar_indice(dados)
    return limite


def info_cache() -> dict:
    """Estado do cache para o painel do dashboard."""
    audios = _ler_indice().get("audios", {})
    itens = []
    total = 0
    if AUDIO_DIR.exists():
        for arquivo in AUDIO_DIR.glob("*.mp3"):
            try:
                tamanho = arquivo.stat().st_size
            except FileNotFoundError:
                continue
            total += tamanho
            meta = audios.get(arquivo.stem, {})
            itens.append(
                {
                    "id": arquivo.stem,
                    "rotulo": meta.get("rotulo") or "Aula narrada",
                    "curso": meta.get("curso") or "",
                    "voz": meta.get("voz") or "",
                    "criado_em": meta.get("criado_em") or "",
                    "tamanho_mb": round(tamanho / (1024 * 1024), 2),
                    "modificado": int(arquivo.stat().st_mtime),
                }
            )
    itens.sort(key=lambda item: item["modificado"], reverse=True)
    return {
        "pasta": str(AUDIO_DIR),
        "limite_mb": limite_atual(),
        "total_mb": round(total / (1024 * 1024), 2),
        "quantidade": len(itens),
        "itens": itens,
    }


def remover_audio(chave: str) -> bool:
    """Apaga um áudio específico. Só aceita a chave do cache (hex de 24)."""
    if not re.fullmatch(r"[0-9a-f]{24}", chave or ""):
        return False
    destino = AUDIO_DIR / f"{chave}.mp3"
    existia = destino.exists()
    destino.unlink(missing_ok=True)
    _esquecer(chave)
    return existia


def limpar_tudo() -> int:
    """Apaga todos os áudios narrados."""
    return limpar_cache(0)
