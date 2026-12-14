"""
Testes da fala efêmera das respostas do mentor.

O que se protege aqui:
- o áudio do mentor não entra no cache/painel das aulas;
- o id é validado (nada de path traversal);
- apagar remove o MP3, o `.part` e a tarefa de geração;
- "fechar a janela" limpa só a pasta `fala/`, sem tocar nas aulas;
- a resposta sai com `no-store` (não fica no cache do navegador).
"""
import asyncio
import os

import pytest

from app.services import tts_service


@pytest.fixture
def cache(tmp_path, monkeypatch):
    monkeypatch.setattr(tts_service, "AUDIO_DIR", tmp_path / "audio")
    tts_service.AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    yield tts_service.AUDIO_DIR
    tts_service._TAREFAS.clear()


def criar_mp3(pasta, id_fala, kb=8):
    pasta_fala = pasta / "fala"
    pasta_fala.mkdir(parents=True, exist_ok=True)
    arquivo = pasta_fala / f"{id_fala}.mp3"
    arquivo.write_bytes(b"ID3" + b"\0" * (kb * 1024))
    return arquivo


def test_fala_nao_entra_no_painel_de_cache(cache):
    criar_mp3(cache, "a" * 32)
    tts_service.registrar_audio("texto da aula", "francisca", "Aula")
    chave = tts_service.chave_cache("texto da aula", "francisca")
    (cache / f"{chave}.mp3").write_bytes(b"\0" * 2048)

    info = tts_service.info_cache()
    assert info["quantidade"] == 1
    assert info["itens"][0]["id"] == chave


def test_caminho_fala_so_aceita_id_hex(cache):
    assert tts_service.caminho_fala("b" * 32) == cache / "fala" / f"{'b' * 32}.mp3"
    assert tts_service.caminho_fala("../../etc/passwd") is None
    assert tts_service.caminho_fala("b" * 31) is None
    assert tts_service.caminho_fala("") is None


def test_remover_fala_apaga_mp3_e_parcial(cache):
    id_fala = "c" * 32
    arquivo = criar_mp3(cache, id_fala)
    parcial = arquivo.with_suffix(".part")
    parcial.write_bytes(b"x")

    assert tts_service.remover_fala(id_fala) is True
    assert not arquivo.exists()
    assert not parcial.exists()
    assert tts_service.remover_fala(id_fala) is False
    assert tts_service.remover_fala("../x") is False


def test_limpar_falas_nao_toca_no_cache_de_aulas(cache):
    aula = cache / "aula.mp3"
    aula.write_bytes(b"\0" * 2048)
    criar_mp3(cache, "d" * 32)

    assert tts_service.limpar_falas(0) == 1
    assert not (cache / "fala" / f"{'d' * 32}.mp3").exists()
    assert aula.exists()


def test_ttl_preserva_fala_recente(cache):
    antiga = criar_mp3(cache, "e" * 32)
    os.utime(antiga, (1000, 1000))
    recente = criar_mp3(cache, "f" * 32)

    assert tts_service.limpar_falas(3600) == 1
    assert not antiga.exists()
    assert recente.exists()


def test_criar_fala_agenda_geracao_e_devolve_id(cache, monkeypatch):
    async def gerar_de_mentira(texto, voz, destino):
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_bytes(b"ID3" + b"\0" * 2048)

    monkeypatch.setattr(tts_service, "_gerar", gerar_de_mentira)

    async def cenario():
        id_fala = tts_service.criar_fala("uma resposta do mentor", "francisca")
        tarefa = tts_service._TAREFAS[id_fala]
        await tarefa
        return id_fala

    id_fala = asyncio.run(cenario())
    assert len(id_fala) == 32
    assert (cache / "fala" / f"{id_fala}.mp3").exists()


# ---------------------------------------------------------------------------
# Rotas: criação, entrega sem cache de navegador e limpeza ao fechar
# ---------------------------------------------------------------------------

def app_de_teste():
    from fastapi import FastAPI
    from app.routers import tts as router_tts

    app = FastAPI()
    app.include_router(router_tts.router)
    return app


def test_rotas_de_fala(tmp_path, monkeypatch):
    from starlette.testclient import TestClient
    from app.routers import tts as router_tts

    monkeypatch.setattr(tts_service, "AUDIO_DIR", tmp_path / "audio")
    id_fala = "1" * 32

    def criar_de_mentira(texto, voz=None):
        criar_mp3(tmp_path / "audio", id_fala)
        return id_fala

    monkeypatch.setattr(router_tts, "criar_fala", criar_de_mentira)
    cliente = TestClient(app_de_teste())

    resposta = cliente.post(
        "/api/tts/fala",
        json={"text": "Uma resposta longa o suficiente para ser narrada.", "voice": "francisca"},
    )
    assert resposta.status_code == 200
    dados = resposta.json()
    assert dados["id"] == id_fala
    assert dados["url"] == f"/api/tts/fala/{id_fala}"

    audio = cliente.get(f"/api/tts/fala/{id_fala}")
    assert audio.status_code == 200
    assert audio.headers["cache-control"] == "no-store"
    assert audio.content.startswith(b"ID3")

    assert cliente.delete(f"/api/tts/fala/{id_fala}").status_code == 200
    assert cliente.get(f"/api/tts/fala/{id_fala}").status_code == 404


def test_limpar_ao_fechar_a_janela(tmp_path, monkeypatch):
    from starlette.testclient import TestClient

    monkeypatch.setattr(tts_service, "AUDIO_DIR", tmp_path / "audio")
    criar_mp3(tmp_path / "audio", "2" * 32)
    aula = tmp_path / "audio" / "aula.mp3"
    aula.write_bytes(b"\0" * 2048)

    cliente = TestClient(app_de_teste())
    resposta = cliente.post("/api/tts/fala/limpar")

    assert resposta.status_code == 200
    assert resposta.json()["removidos"] == 1
    assert aula.exists()


def test_texto_sem_conteudo_falavel_e_recusado():
    from starlette.testclient import TestClient

    cliente = TestClient(app_de_teste())
    resposta = cliente.post(
        "/api/tts/fala",
        json={"text": "```python\nprint('oi')\n```" * 2},
    )
    assert resposta.status_code == 422
