"""
Leitura das aulas em voz alta.

Endpoints:
  GET  /api/tts/voices  — vozes disponíveis
  GET  /api/tts/available — a aula tem narração?
  GET  /api/tts/warm    — prepara o áudio da aula sob demanda
  GET  /api/tts/lesson  — narra a aula curada direto do servidor (streaming)
  GET  /api/tts/ready   — a narração já está inteira no cache?
  POST /api/tts         — narra um texto qualquer (fallback para aula não curada)
  POST /api/tts/fala    — prepara a fala de uma resposta do mentor (efêmera)
  GET  /api/tts/fala/{id} — entrega a fala do mentor (streaming)
  DELETE /api/tts/fala/{id} — apaga uma fala do mentor
  POST /api/tts/fala/limpar — apaga todas as falas ao fechar a janela
  GET  /api/tts/cache   — estado do cache (tamanho, itens, limite)
  DELETE /api/tts/cache/{id} — apaga um áudio
  POST /api/tts/cache/limpar — apaga tudo
  POST /api/tts/cache/limite — muda o teto do cache em MB
"""
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import FileResponse, Response, StreamingResponse
from pydantic import BaseModel, Field

import re
from pathlib import Path

from app.services.courses import get_course
from app.services.curated import load_curated
from app.services.tts_service import (
    LIMITE_CARACTERES,
    VOZES,
    VOZ_PADRAO,
    audio_pronto,
    caminho_cache,
    caminho_fala,
    criar_fala,
    definir_limite,
    gerar_em_segundo_plano,
    info_cache,
    lesson_to_speech_text,
    limpar_cache,
    limpar_falas,
    limpar_tudo,
    normalizar_voz,
    registrar_audio,
    remover_audio,
    remover_fala,
    stream_audio,
    stream_fala,
    voz_do_curso,
)

router = APIRouter(prefix="/api", tags=["tts"])

CABECALHOS = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
}

# Fala do mentor: além de sair do cache do servidor, não pode ficar no cache
# do navegador — o pedido é que o áudio exista só enquanto a janela está aberta.
CABECALHOS_FALA = {
    "Cache-Control": "no-store",
    "X-Accel-Buffering": "no",
}

# `bytes=início-fim`, `bytes=início-` e `bytes=-sufixo`.
_RE_FAIXA = re.compile(r"bytes=(\d*)-(\d*)")


async def _ler_faixa(arquivo: Path, inicio: int, quantidade: int):
    with open(arquivo, "rb") as fonte:
        fonte.seek(inicio)
        restante = quantidade
        while restante > 0:
            pedaco = fonte.read(min(64 * 1024, restante))
            if not pedaco:
                break
            restante -= len(pedaco)
            yield pedaco


def servir_audio(
    arquivo: Path,
    request: Request,
    cache_control: str = "public, max-age=31536000, immutable",
) -> Response:
    """
    Entrega o MP3 aceitando `Range`.

    O `FileResponse` do Starlette desta versão ignora o cabeçalho `Range`, então
    o navegador não consegue pular trecho: ele recomeça o download e a posição
    volta para 0. Com `206 Partial Content`, a barra de posição funciona.
    """
    tamanho = arquivo.stat().st_size
    cabecalhos = {
        "Cache-Control": cache_control,
        "Accept-Ranges": "bytes",
    }

    faixa = _RE_FAIXA.fullmatch((request.headers.get("range") or "").strip())
    if faixa and tamanho:
        inicio_txt, fim_txt = faixa.groups()
        if inicio_txt:
            inicio = int(inicio_txt)
            fim = int(fim_txt) if fim_txt else tamanho - 1
        else:
            # `-N`: os últimos N bytes (usado pelo player para achar o fim).
            inicio = max(0, tamanho - int(fim_txt or 0))
            fim = tamanho - 1
        fim = min(fim, tamanho - 1)
        if inicio <= fim:
            cabecalhos["Content-Range"] = f"bytes {inicio}-{fim}/{tamanho}"
            cabecalhos["Content-Length"] = str(fim - inicio + 1)
            return StreamingResponse(
                _ler_faixa(arquivo, inicio, fim - inicio + 1),
                status_code=206,
                media_type="audio/mpeg",
                headers=cabecalhos,
            )

    return FileResponse(arquivo, media_type="audio/mpeg", headers=cabecalhos)


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=LIMITE_CARACTERES)
    voice: str | None = Field(None, description="francisca | antonio | thalita")


class FalaRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=LIMITE_CARACTERES)
    voice: str | None = Field(None, description="francisca | antonio | thalita | aria | guy | sonia")


class LimiteRequest(BaseModel):
    limite_mb: int = Field(..., ge=50, le=20000, description="Teto do cache em MB")


@router.get("/tts/voices")
async def listar_vozes():
    return {
        "voices": [{"id": chave, "label": chave.capitalize()} for chave in VOZES],
        "default": VOZ_PADRAO,
    }


@router.get("/tts/available")
async def narracao_disponivel(
    course: str = Query("data-science"),
    semester: int = Query(0, ge=0, le=10),
    topic: str = Query(..., min_length=2, max_length=300),
):
    """Diz se a aula tem versão narrada, sem gerar áudio nenhum."""
    get_course(course)
    return {"available": bool(load_curated(course, semester, topic))}


@router.get("/tts/warm")
async def preparar_narracao(
    course: str = Query("data-science"),
    semester: int = Query(0, ge=0, le=10),
    topic: str = Query(..., min_length=2, max_length=300),
    voice: str | None = Query(None),
):
    """
    Prepara o áudio da aula quando o aluno clica em "Ouvir Aula".

    O clique pede a geração e o player começa a tocar em streaming; a tarefa
    continua no servidor mesmo se a janela fechar no meio. Abrir a aula não
    gera nada — o áudio só nasce a pedido.
    """
    get_course(course)
    markdown = load_curated(course, semester, topic)
    if not markdown:
        return {"preparando": False, "motivo": "aula sem versão narrada"}

    texto = lesson_to_speech_text(markdown)
    if not texto:
        return {"preparando": False, "motivo": "aula sem texto falável"}

    voz = voz_do_curso(voice, course)
    pronto = audio_pronto(texto, voz)
    registrar_audio(texto, voz, rotulo=topic, curso=course)
    if not pronto:
        gerar_em_segundo_plano(texto, voz)

    return {
        "preparando": True,
        "pronto": pronto,
        # ~15 caracteres por segundo é a média falada em pt-BR.
        "segundos_estimados": round(len(texto) / 15),
    }


@router.get("/tts/ready")
async def narracao_pronta(
    course: str = Query("data-science"),
    semester: int = Query(0, ge=0, le=10),
    topic: str = Query(..., min_length=2, max_length=300),
    voice: str | None = Query(None),
):
    """
    Diz se o MP3 inteiro já está gravado no cache.

    Em streaming o navegador não recebe o tamanho do arquivo e a barra de
    posição fica sem escala. O frontend consulta este endpoint enquanto ouve:
    quando fica pronto, troca para o arquivo com duração conhecida.
    """
    get_course(course)
    markdown = load_curated(course, semester, topic)
    if not markdown:
        return {"pronto": False}

    texto = lesson_to_speech_text(markdown)
    if not texto:
        return {"pronto": False}

    return {"pronto": audio_pronto(texto, voz_do_curso(voice, course))}


@router.get("/tts/lesson")
async def narrar_aula(
    request: Request,
    course: str = Query("data-science"),
    semester: int = Query(0, ge=0, le=10),
    topic: str = Query(..., min_length=2, max_length=300),
    voice: str | None = Query(None),
):
    """
    Narra a aula curada do servidor.

    O navegador toca direto pela URL, então o som começa em ~1 s (streaming) em
    vez de esperar a aula inteira ser gerada. Aulas sem markdown curado devolvem
    404 — o frontend cai no POST /api/tts.
    """
    get_course(course)  # valida a trilha
    markdown = load_curated(course, semester, topic)
    if not markdown:
        raise HTTPException(status_code=404, detail="Esta aula não tem versão narrada.")

    texto = lesson_to_speech_text(markdown)
    if not texto:
        raise HTTPException(status_code=422, detail="A aula não tem texto falável.")

    voz = voz_do_curso(voice, course)
    registrar_audio(texto, voz, rotulo=topic, curso=course)
    cacheado = caminho_cache(texto, voz)
    if cacheado.exists() and cacheado.stat().st_size > 1024:
        return servir_audio(cacheado, request)

    return StreamingResponse(
        stream_audio(texto, voz),
        media_type="audio/mpeg",
        headers=CABECALHOS,
    )


@router.post("/tts")
async def narrar_texto(request: TTSRequest):
    """Narra qualquer texto. Usado quando a aula não é curada."""
    texto = lesson_to_speech_text(request.text)
    if len(texto) < 20:
        raise HTTPException(status_code=422, detail="Texto insuficiente para narração.")

    voz = normalizar_voz(request.voice)
    registrar_audio(texto, voz, rotulo="Texto avulso")
    cacheado = caminho_cache(texto, voz)
    if cacheado.exists() and cacheado.stat().st_size > 1024:
        return FileResponse(
            cacheado,
            media_type="audio/mpeg",
            headers={"Cache-Control": "public, max-age=31536000, immutable"},
        )

    return StreamingResponse(
        stream_audio(texto, voz),
        media_type="audio/mpeg",
        headers=CABECALHOS,
    )


# ---------------------------------------------------------------------------
# Fala efêmera das respostas do mentor
# ---------------------------------------------------------------------------
# Nada é gerado quando a resposta chega: só no clique em "Ouvir". O MP3 fica
# numa pasta própria, fora do painel de cache, e some quando a última resposta é
# descartada ou quando a janela fecha (`POST /api/tts/fala/limpar`).

@router.post("/tts/fala/limpar")
async def limpar_falas_efemeras():
    """Apaga todas as falas do mentor (chamado ao fechar a janela)."""
    return {"removidos": limpar_falas(0)}


@router.post("/tts/fala")
async def preparar_fala_mentor(request: FalaRequest):
    """Agenda a fala de uma resposta do mentor e devolve o id para ouvir."""
    texto = lesson_to_speech_text(request.text)
    if len(texto) < 20:
        raise HTTPException(status_code=422, detail="Texto insuficiente para narração.")

    id_fala = criar_fala(texto, request.voice)
    return {
        "id": id_fala,
        "url": f"/api/tts/fala/{id_fala}",
        # ~15 caracteres por segundo é a média falada em pt-BR.
        "segundos_estimados": round(len(texto) / 15),
    }


@router.get("/tts/fala/{id_fala}")
async def ouvir_fala(id_fala: str, request: Request):
    """
    Entrega a fala do mentor, em streaming enquanto ela é gerada.

    O primeiro pedaço é lido antes de responder: se o id não existe (janela
    fechada, TTL vencido), o cliente recebe 404 em vez de um 200 vazio.
    """
    destino = caminho_fala(id_fala)
    if destino is None:
        raise HTTPException(status_code=404, detail="Fala não encontrada.")

    if destino.exists() and destino.stat().st_size > 1024:
        return servir_audio(destino, request, cache_control="no-store")

    gerador = stream_fala(id_fala)
    try:
        primeiro = await gerador.__anext__()
    except (FileNotFoundError, StopAsyncIteration):
        raise HTTPException(status_code=404, detail="Fala não encontrada.")

    async def corpo():
        yield primeiro
        async for pedaco in gerador:
            yield pedaco

    return StreamingResponse(
        corpo(),
        media_type="audio/mpeg",
        headers=CABECALHOS_FALA,
    )


@router.delete("/tts/fala/{id_fala}")
async def apagar_fala(id_fala: str):
    """Apaga uma fala do mentor (fim da reprodução ou troca de resposta)."""
    if not remover_fala(id_fala):
        raise HTTPException(status_code=404, detail="Fala não encontrada.")
    return {"removido": True}


# ---------------------------------------------------------------------------
# Gestão do cache de áudio (painel do dashboard)
# ---------------------------------------------------------------------------

@router.get("/tts/cache")
async def estado_do_cache():
    """Tamanho, itens e limite do cache de narração."""
    return info_cache()


@router.delete("/tts/cache/{chave}")
async def apagar_audio(chave: str):
    """Apaga um áudio específico do cache."""
    if not remover_audio(chave):
        raise HTTPException(status_code=404, detail="Áudio não encontrado.")
    return {"removido": True, "cache": info_cache()}


@router.post("/tts/cache/limpar")
async def limpar(manter_mb: int | None = Query(None, ge=0, le=20000)):
    """
    Apaga os áudios mais antigos. Sem `manter_mb`, apaga tudo.

    Com valor, mantém os mais recentes até o teto informado — útil para
    "liberar espaço" sem perder a aula que o aluno está ouvindo.
    """
    removidos = limpar_cache(manter_mb) if manter_mb else limpar_tudo()
    return {"removidos": removidos, "cache": info_cache()}


@router.post("/tts/cache/limite")
async def mudar_limite(request: LimiteRequest):
    """Muda o teto do cache e já poda o que passou dele."""
    limite = definir_limite(request.limite_mb)
    removidos = limpar_cache(limite)
    return {"limite_mb": limite, "removidos": removidos, "cache": info_cache()}
