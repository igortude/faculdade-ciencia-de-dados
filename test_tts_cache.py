"""
Testes da gestão do cache de narração.

O que se protege aqui:
- o índice precisa lembrar qual tópico gerou cada arquivo (nome é hash);
- o limite escolhido no painel sobrevive e é respeitado pela poda;
- "apagar todas" não pode deixar entrada órfã poluindo o painel;
- remoção por id só aceita chave de cache (nada de path traversal).
"""
import os

import pytest

from app.services import tts_service


@pytest.fixture
def cache(tmp_path, monkeypatch):
    """Aponta o cache para um diretório temporário e limpa o índice."""
    monkeypatch.setattr(tts_service, "AUDIO_DIR", tmp_path / "audio")
    tts_service.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    return tts_service.AUDIO_DIR


def criar_audio(pasta, chave, kb=64):
    arquivo = pasta / f"{chave}.mp3"
    arquivo.write_bytes(b"\0" * (kb * 1024))
    # mtimes distintos: a poda ordena por data
    os.utime(arquivo, (1700000000, 1700000000))
    return arquivo


def test_indice_guarda_rotulo_e_soma_tamanho(cache):
    tts_service.registrar_audio("texto da aula", "francisca", "Variáveis em Python", "data-science")
    chave = tts_service.chave_cache("texto da aula", "francisca")
    criar_audio(cache, chave, kb=512)

    info = tts_service.info_cache()
    assert info["quantidade"] == 1
    assert info["total_mb"] == pytest.approx(0.5, abs=0.01)
    item = info["itens"][0]
    assert item["id"] == chave
    assert item["rotulo"] == "Variáveis em Python"
    assert item["curso"] == "data-science"
    assert item["voz"] == "francisca"


def test_limite_escolhido_sobrevive_e_tem_piso(cache):
    assert tts_service.limite_atual() == tts_service.settings.AUDIO_CACHE_MB
    assert tts_service.definir_limite(120) == 120
    assert tts_service.limite_atual() == 120
    # Abaixo do piso: nunca aceita menos de 50 MB
    assert tts_service.definir_limite(5) == 50


def test_poda_remove_os_mais_antigos_e_limpa_o_indice(cache):
    for i in range(3):
        texto = f"aula {i}"
        tts_service.registrar_audio(texto, "francisca", f"Aula {i}")
        arquivo = criar_audio(cache, tts_service.chave_cache(texto, "francisca"), kb=600)
        os.utime(arquivo, (1700000000 + i, 1700000000 + i))

    # 3 x 600 KB; mantendo 1 MB, sobra só a mais nova
    removidos = tts_service.limpar_cache(1)
    assert removidos == 2

    info = tts_service.info_cache()
    assert info["quantidade"] == 1
    assert info["itens"][0]["rotulo"] == "Aula 2"


def test_apagar_um_audio_especifico(cache):
    tts_service.registrar_audio("texto", "antonio", "Aula X")
    chave = tts_service.chave_cache("texto", "antonio")
    criar_audio(cache, chave)

    assert tts_service.remover_audio(chave) is True
    assert tts_service.info_cache()["quantidade"] == 0
    assert chave not in tts_service._ler_indice().get("audios", {})


def test_chave_invalida_nao_apaga_nada(cache):
    criar_audio(cache, "a" * 24)
    assert tts_service.remover_audio("../../etc/passwd") is False
    assert tts_service.remover_audio("a" * 23) is False
    assert len(list(cache.glob("*.mp3"))) == 1


def test_limpar_tudo_nao_deixa_orfao(cache):
    for i in range(2):
        texto = f"aula {i}"
        tts_service.registrar_audio(texto, "francisca", f"Aula {i}")
        criar_audio(cache, tts_service.chave_cache(texto, "francisca"))

    assert tts_service.limpar_tudo() == 2
    info = tts_service.info_cache()
    assert info["quantidade"] == 0
    assert info["total_mb"] == 0
    assert tts_service._ler_indice().get("audios", {}) == {}


def test_arquivo_sem_indice_aparece_com_rotulo_generico(cache):
    """Áudio gerado antes do índice existir não pode virar item invisível."""
    criar_audio(cache, "b" * 24)
    info = tts_service.info_cache()
    assert info["quantidade"] == 1
    assert info["itens"][0]["rotulo"] == "Aula narrada"


# ---------------------------------------------------------------------------
# Entrega do MP3: o player precisa de `Range` para pular trechos
# ---------------------------------------------------------------------------
# O FileResponse do Starlette instalado ignora o cabeçalho `Range`: o navegador
# recomeça o download e a posição volta para 0. Estes testes garantem o 206.

def app_de_teste(arquivo):
    from fastapi import FastAPI, Request
    from app.routers.tts import servir_audio

    app = FastAPI()

    @app.get("/audio")
    async def audio(request: Request):
        return servir_audio(arquivo, request)

    return app


def test_entrega_completa_sem_range(tmp_path):
    from starlette.testclient import TestClient

    arquivo = tmp_path / "aula.mp3"
    arquivo.write_bytes(bytes(range(256)) * 40)  # 10 KB previsíveis

    resposta = TestClient(app_de_teste(arquivo)).get("/audio")
    assert resposta.status_code == 200
    assert resposta.headers["accept-ranges"] == "bytes"
    assert resposta.headers["content-length"] == str(arquivo.stat().st_size)
    assert resposta.content == arquivo.read_bytes()


def test_faixa_do_meio_devolve_206(tmp_path):
    from starlette.testclient import TestClient

    conteudo = bytes(range(256)) * 40
    arquivo = tmp_path / "aula.mp3"
    arquivo.write_bytes(conteudo)

    resposta = TestClient(app_de_teste(arquivo)).get("/audio", headers={"Range": "bytes=1000-1999"})
    assert resposta.status_code == 206
    assert resposta.headers["content-range"] == f"bytes 1000-1999/{len(conteudo)}"
    assert resposta.headers["content-length"] == "1000"
    assert resposta.content == conteudo[1000:2000]


def test_faixa_aberta_e_sufixo(tmp_path):
    from starlette.testclient import TestClient

    conteudo = b"0123456789" * 100
    arquivo = tmp_path / "aula.mp3"
    arquivo.write_bytes(conteudo)
    cliente = TestClient(app_de_teste(arquivo))

    meio = cliente.get("/audio", headers={"Range": "bytes=500-"})
    assert meio.status_code == 206
    assert meio.content == conteudo[500:]

    # `-N` = últimos N bytes; é como o player descobre o fim do arquivo
    fim = cliente.get("/audio", headers={"Range": "bytes=-50"})
    assert fim.status_code == 206
    assert fim.content == conteudo[-50:]


def test_faixa_invalida_cai_no_arquivo_inteiro(tmp_path):
    from starlette.testclient import TestClient

    arquivo = tmp_path / "aula.mp3"
    arquivo.write_bytes(b"x" * 500)

    resposta = TestClient(app_de_teste(arquivo)).get("/audio", headers={"Range": "bytes=900-1000"})
    assert resposta.status_code in (200, 416)
    if resposta.status_code == 200:
        assert resposta.content == b"x" * 500
