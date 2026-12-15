"""
Versões das aulas: guardar, listar, voltar e podar o histórico.

Cobre o botão "Nova versão" (outra explicação do mesmo tópico) e a garantia
de que a segunda versão não é a aula curada servida de novo.
"""
import asyncio

import pytest
from fastapi.testclient import TestClient

import app.services.database as db_mod
import app.services.mentor_service as mentor_service
from app.config import settings
from app.services.database import init_db, save_lesson_version
from app.services.lesson_generator import build_lesson_prompt
from main import app

client = TestClient(app, base_url="http://127.0.0.1:8000")

CONTEUDO = "# Aula\n\n## 🎯 Objetivo da Aula\nEntender o conceito.\n\n" + ("Texto da aula. " * 20)


@pytest.fixture(scope="module", autouse=True)
def banco_temporario(tmp_path_factory):
    original = db_mod.DB_PATH
    db_mod.DB_PATH = str(tmp_path_factory.mktemp("db") / "adsu_versions.db")
    db_mod._db_dir_created = False
    init_db()
    yield
    db_mod.DB_PATH = original


def criar_versao(topic, content, course="data-science"):
    resposta = client.post(
        "/api/lesson/versions",
        json={
            "topic": topic,
            "course": course,
            "semester": 1,
            "module": 1,
            "content": content,
            "model": "modelo-de-teste",
        },
    )
    assert resposta.status_code == 200, resposta.text
    return resposta.json()


def test_salva_lista_e_abre_versao():
    dados = criar_versao("Tópico de teste", CONTEUDO)
    versao = dados["version"]
    assert versao["variant"] == 1
    assert versao["chars"] == len(CONTEUDO)
    assert dados["total"] == 1

    lista = client.get(
        "/api/lesson/versions",
        params={"topic": "Tópico de teste", "course": "data-science"},
    )
    assert lista.status_code == 200
    corpo = lista.json()
    assert corpo["total"] == 1
    assert corpo["versions"][0]["id"] == versao["id"]
    assert "content" not in corpo["versions"][0]
    assert corpo["max"] >= 1

    completa = client.get(f"/api/lesson/versions/{versao['id']}")
    assert completa.status_code == 200
    assert completa.json()["content"] == CONTEUDO


def test_texto_igual_reaproveita_a_versao():
    criar_versao("Tópico repetido", CONTEUDO)
    dados = criar_versao("Tópico repetido", CONTEUDO)
    assert dados["version"]["variant"] == 1
    assert dados["total"] == 1


def test_poda_as_versoes_mais_antigas(monkeypatch):
    monkeypatch.setattr(settings, "LESSON_VERSIONS_MAX", 3)

    for indice in range(1, 6):
        criar_versao("Tópico com teto", f"{CONTEUDO}\n\nTentativa {indice}.")

    corpo = client.get(
        "/api/lesson/versions",
        params={"topic": "Tópico com teto", "course": "data-science"},
    ).json()
    assert corpo["total"] == 3
    # As três mais recentes sobrevivem: variantes 3, 4 e 5.
    assert [v["variant"] for v in corpo["versions"]] == [3, 4, 5]


def test_apaga_versao_e_devolve_404():
    versao = criar_versao("Tópico descartável", CONTEUDO)["version"]

    apagou = client.delete(f"/api/lesson/versions/{versao['id']}")
    assert apagou.status_code == 200
    assert apagou.json() == {"deleted": True, "id": versao["id"]}

    assert client.get(f"/api/lesson/versions/{versao['id']}").status_code == 404
    assert client.delete(f"/api/lesson/versions/{versao['id']}").status_code == 404


def test_conteudo_curto_e_recusado():
    resposta = client.post(
        "/api/lesson/versions",
        json={
            "topic": "Curto demais",
            "course": "data-science",
            "semester": 1,
            "module": 1,
            "content": "muito curto",
        },
    )
    assert resposta.status_code == 422


def test_prompt_de_reescrita_pede_outra_abordagem():
    primeira = build_lesson_prompt("Regressão Linear")
    assert "<reescrita>" not in primeira

    reescrita = build_lesson_prompt(
        "Regressão Linear",
        variante=2,
        resumo_anterior="## Objetivo\nAprender a reta.",
        aula_base="# Aula curada",
    )
    assert "VERSÃO 2" in reescrita
    assert "Resumo da versão anterior" in reescrita
    assert "<material_base>" in reescrita
    assert "Não reaproveite frases" in reescrita


def test_estagio_errado_ainda_serve_a_aula_curada(monkeypatch):
    """
    O botão \"Gerar Aula\" manda o estágio padrão (1). Para um tópico do estágio
    0 a aula tem que continuar vindo do markdown curado, não do modelo.
    """
    topico = "Como um LLM funciona sem matemática: tokens, contexto e alucinação"
    chamou = {"modelo": False}

    async def falso_stream_chat(message, model=None, system_prompt=None, history=None, options=None):
        chamou["modelo"] = True
        yield "data: AULA DO MODELO\n\n"

    monkeypatch.setattr(mentor_service, "stream_chat", falso_stream_chat)
    monkeypatch.setattr(
        mentor_service, "get_mentor_model", lambda *a, **k: ("modelo", "system")
    )
    monkeypatch.setattr(mentor_service, "build_mentor_context", lambda: "")

    async def coletar():
        return [
            frame
            async for frame in mentor_service.generate_lesson_stream(
                topico, semester=1, module=1, course="ai-engineering"
            )
        ]

    frames = asyncio.run(coletar())
    assert chamou["modelo"] is False
    assert frames[-1] == "data: [DONE]\n\n"
    texto = "".join(f[6:].replace("\\n", "\n") for f in frames[:-1])
    assert "## 🎯 Objetivo da Aula" in texto
    assert "## ➡️ Próximo Passo" in texto


def test_variante_nao_serve_a_aula_curada_de_novo(monkeypatch):
    topico = "Como um LLM funciona sem matemática: tokens, contexto e alucinação"
    save_lesson_version(
        topic_id="como-um-llm-funciona-sem-matematica-tokens-contexto-e-alucinacao",
        topic=topico,
        course="ai-engineering",
        semester=0,
        module=1,
        content=CONTEUDO,
        model=None,
    )

    capturado = {}

    async def falso_stream_chat(message, model=None, system_prompt=None, history=None, options=None):
        capturado["mensagem"] = message
        yield "data: AULA NOVA\n\n"
        yield "data: [DONE]\n\n"

    monkeypatch.setattr(mentor_service, "stream_chat", falso_stream_chat)
    monkeypatch.setattr(
        mentor_service, "get_mentor_model", lambda *a, **k: ("modelo", "system")
    )
    monkeypatch.setattr(mentor_service, "build_mentor_context", lambda: "")

    async def coletar():
        return [
            frame
            async for frame in mentor_service.generate_lesson_stream(
                topico, semester=0, module=1, course="ai-engineering", variante=2
            )
        ]

    frames = asyncio.run(coletar())
    assert frames[-1] == "data: [DONE]\n\n"
    assert "data: AULA NOVA" in frames[0]
    # A versão 2 vai para o modelo, com o resumo do que já foi dito.
    assert "VERSÃO 2" in capturado["mensagem"]
    assert "Resumo da versão anterior" in capturado["mensagem"]
