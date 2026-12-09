"""
Testes de Integração e E2E para a Fase 5 (Revisão Espaçada - FSRS).
Valida a geração de flashcards, a fila de cards pendentes,
o recálculo FSRS (py-fsrs) e a atualização no /health.

Para rodar: venv/bin/pytest test_phase5.py -v
"""
import pytest
from fastapi.testclient import TestClient
import os
import shutil
from datetime import datetime, timezone, timedelta

from main import app
from app.services.database import DB_PATH, get_db_connection
from app.config import settings

client = TestClient(app, base_url="http://127.0.0.1:8000")  # Host local: o app recusa outros (DNS rebinding)

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    """Garante ambiente isolado e limpo para testes de FSRS."""
    original_db = DB_PATH
    original_chroma = settings.CHROMA_PATH
    
    test_db = DB_PATH.replace("adsu.db", "adsu_test_fsrs.db")
    test_chroma = settings.CHROMA_PATH + "_test_fsrs"
    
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

    os.makedirs(os.path.dirname(test_db), exist_ok=True)
    
    # Sobrescreve as variáveis globais
    import app.services.database as db_mod
    db_mod.DB_PATH = test_db
    settings.CHROMA_PATH = test_chroma
    
    # Inicializa
    from app.services.database import init_db
    init_db()
    
    yield
    
    # Limpeza final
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
            
    db_mod.DB_PATH = original_db
    settings.CHROMA_PATH = original_chroma


@pytest.mark.anyio
async def test_generate_flashcards_from_lesson_and_fallback():
    """Valida se o gerador extrai flashcards FSRS de forma resiliente."""
    from app.services.quiz_service import generate_flashcards_for_lesson
    
    lesson_sections = {
        "Objetivo": "Aprender sobre Regressão Linear.",
        "Conceito Intuitivo": "Regressão linear é como traçar a melhor linha reta sobre pontos para prever valores.",
        "Explicação Técnica": "O modelo minimiza a soma dos quadrados dos resíduos (RSS) para ajustar a reta."
    }
    
    # Chamamos a geração (rodará com fallback rápido se o Ollama não responder imediatamente)
    cards = await generate_flashcards_for_lesson(
        topic_id="Linear Regression",
        lesson_sections=lesson_sections
    )
    
    assert len(cards) > 0
    assert "concept" in cards[0]
    assert "question" in cards[0]
    assert "answer" in cards[0]
    assert cards[0]["card_id"] > 0


def test_get_pending_reviews_flow():
    """Valida se a rota retorna os cards pendentes de revisão."""
    response = client.get("/api/reviews/pending")
    assert response.status_code == 200
    data = response.json()
    assert "cards" in data
    assert "count" in data
    # Como geramos cartões com due = agora (UTC) no teste anterior, eles devem estar pendentes!
    assert data["count"] > 0
    assert data["cards"][0]["topic_id"] == "Linear Regression"


def test_submit_review_again_recalculation():
    """Valida que avaliar com 'Again' (1) reagenda o card para revisão imediata."""
    # 1. Pega o primeiro card pendente
    pending_response = client.get("/api/reviews/pending")
    cards = pending_response.json()["cards"]
    card_to_review = cards[0]
    
    # 2. Submete nota 'Again' (1)
    submit_payload = {
        "card_id": card_to_review["card_id"],
        "rating": 1  # Rating.Again
    }
    response = client.post("/api/reviews/submit", json=submit_payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["status"] == "success"
    
    # 3. No FSRS, 'Again' reagenda para minutos/horas (due deve ser curtíssimo)
    # Vamos verificar no banco SQLite os novos parâmetros
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM flashcards WHERE card_id = ?", (card_to_review["card_id"],))
    row = cursor.fetchone()
    conn.close()
    
    assert row["state"] == 1  # State.Learning
    assert row["stability"] < 2.0  # Estabilidade reduzida
    assert row["due"] is not None


def test_submit_review_easy_recalculation():
    """Valida que avaliar com 'Easy' (4) joga o card para frente com alta estabilidade."""
    # 1. Pega o mesmo card
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM flashcards LIMIT 1")
    card_data = cursor.fetchone()
    conn.close()
    
    # 2. Submete nota 'Easy' (4)
    submit_payload = {
        "card_id": card_data["card_id"],
        "rating": 4  # Rating.Easy
    }
    response = client.post("/api/reviews/submit", json=submit_payload)
    assert response.status_code == 200
    res_data = response.json()
    assert res_data["status"] == "success"
    
    # 3. Garante que estabilidade aumentou
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM flashcards WHERE card_id = ?", (card_data["card_id"],))
    updated = cursor.fetchone()
    conn.close()
    
    old_stability = card_data["stability"] if card_data["stability"] is not None else 0.0
    assert updated["stability"] > old_stability
    
    # A data 'due' deve ser no futuro
    due_dt = datetime.fromisoformat(updated["due"])
    now = datetime.now(timezone.utc)
    # Garante que due é maior que agora
    assert due_dt > now


def test_health_check_fsrs_sync():
    """Valida que o health check monitora corretamente os cards pendentes de FSRS."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "student" in data
    assert "reviews_pending" in data["student"]
    # Deve ser um número inteiro >= 0
    assert isinstance(data["student"]["reviews_pending"], int)
