"""
Testes do Acervo — biblioteca pessoal que o modelo local consulta (RAG).

Roda isolado: usa um diretório ChromaDB temporário e o remove ao final,
para não misturar material de teste com o acervo real do aluno.

Para rodar: venv/bin/pytest test_acervo.py -v
"""
import shutil

import pytest
from fastapi.testclient import TestClient

import app.services.memory_service as memory
from app.config import settings
from main import app
from app.services.acervo_service import (
    _assert_public_url,
    acervo_stats,
    chunk_text,
    delete_source,
    extract_document,
    html_to_text,
    ingest_text,
    list_sources,
    search_acervo,
)

# O app só aceita Host localhost/127.0.0.1 (proteção contra DNS rebinding).
client = TestClient(app, base_url="http://127.0.0.1:8000")


@pytest.fixture(scope="module", autouse=True)
def isolated_chroma():
    """Aponta o ChromaDB para um diretório de teste e limpa tudo ao final."""
    original = settings.CHROMA_PATH
    test_path = original.rstrip("/") + "_acervo_test"

    shutil.rmtree(test_path, ignore_errors=True)
    settings.CHROMA_PATH = test_path
    memory._chroma_client = None

    yield

    memory._chroma_client = None
    settings.CHROMA_PATH = original
    shutil.rmtree(test_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# Unidades
# ---------------------------------------------------------------------------

def test_chunk_text_respeita_tamanho_e_preserva_conteudo():
    text = "\n\n".join(f"Parágrafo {i}: " + ("conteúdo de estudo " * 20) for i in range(12))
    chunks = chunk_text(text, size=600, overlap=100)

    assert len(chunks) >= 3
    assert all(chunk.strip() for chunk in chunks)
    assert all(len(chunk) <= 600 + 100 + 10 for chunk in chunks)
    assert "Parágrafo 0" in chunks[0]
    assert any("Parágrafo 11" in chunk for chunk in chunks)


def test_chunk_text_texto_vazio():
    assert chunk_text("") == []
    assert chunk_text("   \n\n  ") == []


def test_html_to_text_extrai_titulo_e_remove_script():
    html = """
    <html><head><title>Intervalo de Confiança</title>
    <style>body{color:red}</style></head>
    <body><nav>menu</nav>
    <h1>Intervalo de Confiança</h1>
    <p>É uma faixa de valores plausíveis para o parâmetro.</p>
    <script>alert('x')</script>
    <footer>rodapé</footer></body></html>
    """
    title, text = html_to_text(html)

    assert title == "Intervalo de Confiança"
    assert "faixa de valores plausíveis" in text
    assert "alert" not in text
    assert "menu" not in text
    assert "rodapé" not in text


def test_url_interna_bloqueada():
    with pytest.raises(ValueError):
        _assert_public_url("http://127.0.0.1:8000/admin")
    with pytest.raises(ValueError):
        _assert_public_url("http://localhost/segredo")
    with pytest.raises(ValueError):
        _assert_public_url("file:///etc/passwd")
    with pytest.raises(ValueError):
        _assert_public_url("http://10.0.0.5/")


def test_extract_document_markdown_e_formato_invalido():
    title, text, origin = extract_document(
        "resumo-aula.md",
        "# Resumo\n\nA média é uma medida de tendência central.".encode("utf-8"),
    )
    assert title == "resumo aula"
    assert "medida de tendência central" in text
    assert origin == "resumo-aula.md"

    with pytest.raises(ValueError):
        extract_document("virus.exe", b"MZ\x90\x00binario")


# ---------------------------------------------------------------------------
# Indexação e busca
# ---------------------------------------------------------------------------

def test_ingest_search_list_delete():
    material = (
 "A estatística descritiva resume os dados observados. A média soma os valores "
 "e divide pela quantidade. A mediana é o valor do meio quando os dados estão ordenados. "
 "A moda é o valor mais frequente. O desvio padrão mede a dispersão em torno da média. "
    ) * 4

    resumo = ingest_text(
        title="Resumo de Estatística Descritiva",
        text=material,
        origin="nota:resumo-estatistica",
        kind="nota",
    )
    assert resumo["chunks"] >= 1
    assert resumo["chars"] > 100

    achados = search_acervo("o que é desvio padrão e dispersão?", n_results=3)
    assert achados
    assert "desvio padrão" in achados[0]["text"].lower()
    assert achados[0]["metadata"]["title"] == "Resumo de Estatística Descritiva"

    fontes = list_sources()
    assert any(source["source_id"] == resumo["source_id"] for source in fontes)

    stats = acervo_stats()
    assert stats["sources"] >= 1
    assert stats["chunks"] >= resumo["chunks"]

    # Reindexar a mesma origem substitui, não duplica
    before = acervo_stats()["chunks"]
    ingest_text(
        title="Resumo de Estatística Descritiva",
        text=material,
        origin="nota:resumo-estatistica",
        kind="nota",
    )
    assert acervo_stats()["chunks"] == before

    assert delete_source(resumo["source_id"]) is True
    assert all(source["source_id"] != resumo["source_id"] for source in list_sources())


def test_delete_source_id_invalido():
    with pytest.raises(ValueError):
        delete_source("../../etc/passwd")


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

def test_endpoint_nota_lista_busca_e_remove():
    resposta = client.post(
        "/api/acervo/nota",
        json={
            "title": "Aula de SQL",
            "text": "SELECT filtra linhas. WHERE aplica condições. JOIN combina tabelas "
                    "por uma chave em comum. GROUP BY agrega resultados por categoria.",
        },
    )
    assert resposta.status_code == 200
    criado = resposta.json()
    assert criado["kind"] == "nota"
    assert criado["chunks"] >= 1

    lista = client.get("/api/acervo")
    assert lista.status_code == 200
    corpo = lista.json()
    assert corpo["stats"]["sources"] >= 1
    assert any(source["source_id"] == criado["source_id"] for source in corpo["sources"])

    busca = client.get("/api/acervo/busca", params={"q": "como combinar tabelas?", "n": 3})
    assert busca.status_code == 200
    resultados = busca.json()["results"]
    assert resultados
    assert "join" in resultados[0]["text"].lower()

    remocao = client.delete(f"/api/acervo/{criado['source_id']}")
    assert remocao.status_code == 200
    assert remocao.json()["removed"] is True

    remocao_de_novo = client.delete(f"/api/acervo/{criado['source_id']}")
    assert remocao_de_novo.status_code == 404


def test_endpoint_nota_curta_rejeitada():
    resposta = client.post("/api/acervo/nota", json={"title": "x", "text": "curto"})
    assert resposta.status_code == 422


def test_endpoint_arquivo_envia_corpo_bruto():
    conteudo = (
        "Pandas é uma biblioteca de manipulação de dados. O DataFrame é uma tabela "
        "com linhas e colunas rotuladas. O método groupby agrupa e permite agregações."
    ).encode("utf-8")

    resposta = client.post(
        "/api/acervo/arquivo",
        content=conteudo,
        headers={"X-Filename": "pandas-intro.txt", "Content-Type": "application/octet-stream"},
    )
    assert resposta.status_code == 200
    criado = resposta.json()
    assert criado["title"] == "pandas intro"

    assert client.delete(f"/api/acervo/{criado['source_id']}").status_code == 200
