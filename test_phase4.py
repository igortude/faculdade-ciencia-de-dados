"""
Testes de Integração e E2E para a Fase 4 (Memória & Pesquisa) da ADSU.
Valida o pipeline completo de banco SQLite, ChromaDB, busca semântica,
agente de pesquisa Tavily e endpoints de progresso.

Para rodar: venv/bin/pytest test_phase4.py -v
"""
import pytest
from fastapi.testclient import TestClient
import os
import shutil

from main import app
from app.services.database import DB_PATH, get_db_connection
from app.config import settings

client = TestClient(app, base_url="http://127.0.0.1:8000")  # Host local: o app recusa outros (DNS rebinding)

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    """Garante ambiente limpo para testes sem corromper banco principal."""
    # Guarda caminhos originais
    original_db = DB_PATH
    original_chroma = settings.CHROMA_PATH
    
    # Define caminhos de teste temporários no data/
    test_db = DB_PATH.replace("adsu.db", "adsu_test.db")
    test_chroma = settings.CHROMA_PATH + "_test"
    
    # Garante que qualquer diretório de teste anterior seja removido antes de iniciar
    if os.path.exists(test_db):
        try:
            os.remove(test_db)
        except Exception:
            pass
    if os.path.exists(test_chroma):
        try:
            shutil.rmtree(test_chroma)
        except Exception:
            pass

    # Cria diretórios limpos
    os.makedirs(os.path.dirname(test_db), exist_ok=True)
    
    # Sobrescreve as variáveis globais temporariamente
    import app.services.database as db_mod
    db_mod.DB_PATH = test_db
    settings.CHROMA_PATH = test_chroma
    
    # Inicializa bancos de teste
    from app.services.database import init_db
    from app.services.memory_service import init_collections
    init_db()
    init_collections()
    
    yield
    
    # Limpa arquivos de teste ao terminar a suíte
    if os.path.exists(test_db):
        try:
            os.remove(test_db)
        except Exception:
            pass
    if os.path.exists(test_chroma):
        try:
            shutil.rmtree(test_chroma)
        except Exception:
            pass
            
    # Restaura caminhos
    db_mod.DB_PATH = original_db
    settings.CHROMA_PATH = original_chroma


def test_health_check_endpoint():
    """Valida se o health check responde indicando status ok do SQLite e ChromaDB."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "sqlite" in data["services"]
    assert "chromadb" in data["services"]
    assert data["services"]["sqlite"] == "ok"
    assert data["services"]["chromadb"] == "ok"
    assert "student" in data
    assert data["student"]["lessons_completed"] == 0
    assert data["student"]["streak"] == 0


def test_complete_lesson_and_progress_flow():
    """Valida ciclo de conclusão de aula, indexação de notas, streak e progresso do estudante."""
    from app.routers.lessons import normalize_topic_id
    from app.services.lesson_generator import SUGGESTED_TOPICS

    # Usa o primeiro tópico real do currículo, sem fixar o nome: a grade muda.
    primeiro_topico = SUGGESTED_TOPICS[1][0]["topic"]
    primeiro_id = normalize_topic_id(primeiro_topico)
    lesson_payload = {
        "topic_id": primeiro_id,
        "score": 90,
        "semester": 1,
        "lesson_sections": {
            "Conceito Intuitivo": "Pandas é como uma planilha Excel superpoderosa no Python.",
            "Explicação Técnica": "DataFrame é uma estrutura de dados bidimensional contendo linhas e colunas rotuladas."
        }
    }
    
    # 1. Completa a aula
    response = client.post("/api/lesson/complete", json=lesson_payload)
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert data["streak"] == 1
    
    # 2. Verifica se está registrado no SQLite
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM completed_lessons WHERE topic_id = ?", (primeiro_id,))
    row = cursor.fetchone()
    assert row is not None
    assert row["score"] == 90
    conn.close()
    
    # 3. Testa endpoint de progresso
    prog_response = client.get("/api/student/progress")
    assert prog_response.status_code == 200
    prog_data = prog_response.json()
    assert prog_data["completed_count"] == 1
    assert prog_data["streak"] == 1
    assert prog_data["percentage"] > 0
    assert prog_data["by_semester"]["1"]["completed"] == 1
    
    # 4. Testa busca semântica nas notas de aula salvas no ChromaDB
    search_response = client.get("/api/lesson/search-notes?q=planilha excel")
    assert search_response.status_code == 200
    search_data = search_response.json()
    assert search_data["count"] > 0
    assert "excel" in search_data["results"][0]["text"].lower()
    assert search_data["results"][0]["metadata"]["topic_id"] == primeiro_id


def test_suggest_next_topic():
    """Valida se o algoritmo de recomendação de estudo sugere o próximo tópico correto."""
    from app.services.lesson_generator import SUGGESTED_TOPICS

    primeiro_topico = SUGGESTED_TOPICS[1][0]["topic"]

    # Inicialmente, já temos 1 aula concluída (do teste anterior), deve sugerir a segunda
    response = client.get("/api/student/suggest-next")
    assert response.status_code == 200
    data = response.json()
    assert data["found"] is True
    assert data["semester"] == 1
    
    next_topic_id = data["topic"]["topic"]
    assert next_topic_id != primeiro_topico
    
    # Marca esta segunda aula sugerida como concluída
    client.post("/api/lesson/complete", json={
        "topic_id": next_topic_id,
        "score": 100,
        "semester": 1
    })
    
    # Deve sugerir a terceira aula agora
    response2 = client.get("/api/student/suggest-next")
    assert response2.status_code == 200
    data2 = response2.json()
    assert data2["found"] is True
    assert data2["topic"]["topic"] != next_topic_id
    assert data2["topic"]["topic"] != primeiro_topico


def test_research_endpoint_safe_fallback():
    """Valida se o endpoint de pesquisa web responde de forma segura mesmo se a API estiver sem chave."""
    response = client.get("/api/research?q=python pandas documentation")
    assert response.status_code == 200
    data = response.json()
    assert "results" in data
    assert "formatted" in data
    # Se a chave estiver ausente no .env (ou for vazia), os resultados devem ser vazios de forma amigável
    if not settings.TAVILY_API_KEY:
        assert len(data["results"]) == 0
        assert data["formatted"] == ""


def test_difficulty_recording_flow():
    """Valida que podemos gravar e ler dificuldades no banco de memórias do ChromaDB de forma isolada."""
    from app.services.memory_service import record_difficulty, get_difficulties
    
    record_difficulty(
        topic_id="diff-test-123",
        topic="Pandas DataFrame",
        lesson_id="pandas-intro",
        description="Confundiu .iloc e .loc na indexação."
    )
    
    diffs = get_difficulties(topic="Pandas DataFrame")
    assert len(diffs) > 0
    assert diffs[0]["description"] == "Confundiu .iloc e .loc na indexação."
    assert diffs[0]["topic"] == "Pandas DataFrame"
