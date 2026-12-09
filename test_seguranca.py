"""
Testes das proteções de rede e do executor de código.

O app não tem login e executa código do aluno, então ele precisa recusar:
- pedidos com Host que não seja localhost (DNS rebinding);
- escrita vinda de páginas de outros sites (CSRF);
- vazamento das chaves do .env para o código executado.

Para rodar: venv/bin/pytest test_seguranca.py -v
"""
import asyncio
import os

from fastapi.testclient import TestClient

from main import app
from app.services.code_runner import execute_python_code

local = TestClient(app, base_url="http://127.0.0.1:8000")
ORIGEM_LOCAL = "http://127.0.0.1:8000"


def test_host_local_e_aceito():
    assert local.get("/health").status_code == 200
    assert TestClient(app, base_url="http://localhost:8000").get("/health").status_code == 200


def test_host_de_outro_dominio_e_recusado():
    # Um site que aponta o próprio domínio para 127.0.0.1 manda o Host dele.
    externo = TestClient(app, base_url="http://atacante.example:8000")
    assert externo.get("/health").status_code == 400
    resp = externo.post("/api/code/execute", json={"code": "print(1)"})
    assert resp.status_code == 400


def test_escrita_de_outra_origem_e_recusada():
    for rota, corpo in [
        ("/api/code/execute", {"code": "print(1)"}),
        ("/api/acervo/nota", {"title": "x", "text": "y"}),
    ]:
        resp = local.post(rota, json=corpo, headers={"Origin": "https://atacante.example"})
        assert resp.status_code == 403, rota


def test_post_simples_de_outro_site_e_recusado():
    # text/plain não dispara preflight de CORS: precisa ser barrado pela Origin.
    resp = local.post(
        "/api/acervo/arquivo",
        content=b"conteudo injetado por outro site " * 3,
        headers={"Origin": "https://atacante.example", "Content-Type": "text/plain"},
    )
    assert resp.status_code == 403


def test_escrita_da_propria_origem_passa_pela_protecao():
    # Corpo inválido de propósito: 422 prova que o pedido chegou à rota.
    resp = local.post("/api/acervo/nota", json={}, headers={"Origin": ORIGEM_LOCAL})
    assert resp.status_code == 422


def test_leitura_de_outra_origem_nao_e_bloqueada_pelo_filtro_de_escrita():
    resp = local.get("/health", headers={"Origin": "https://atacante.example"})
    assert resp.status_code == 200
    assert "access-control-allow-origin" not in resp.headers


def test_codigo_do_aluno_nao_ve_as_chaves_do_servidor():
    os.environ["ARENA_API_KEY"] = "segredo-de-teste"
    os.environ["TAVILY_API_KEY"] = "outro-segredo"
    try:
        result = asyncio.run(execute_python_code(
            "import os\n"
            "print(os.environ.get('ARENA_API_KEY'), os.environ.get('TAVILY_API_KEY'))\n"
            "print(sum([2, 2]))"
        ))
    finally:
        del os.environ["ARENA_API_KEY"], os.environ["TAVILY_API_KEY"]
    assert result["success"], result
    assert "segredo" not in result["output"]
    assert result["output"].split() == ["None", "None", "4"]
