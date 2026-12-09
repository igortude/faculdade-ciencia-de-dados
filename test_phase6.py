"""
Testes de Integração e E2E para a Fase 6 (Projetos & Portfolio).
Valida a geração autônoma, API de sugestões, banco SQLite de portfólio e fluxos de conclusão.

Para rodar: venv/bin/pytest test_phase6.py -v
"""
import pytest
from fastapi.testclient import TestClient
import os
import shutil
from datetime import datetime, timezone

from main import app
from app.services.database import DB_PATH, get_db_connection
from app.config import settings

client = TestClient(app, base_url="http://127.0.0.1:8000")  # Host local: o app recusa outros (DNS rebinding)

@pytest.fixture(scope="module", autouse=True)
def setup_test_db():
    """Garante ambiente isolado e limpo para testes de Projetos."""
    original_db = DB_PATH
    original_chroma = settings.CHROMA_PATH
    
    test_db = DB_PATH.replace("adsu.db", "adsu_test_projects.db")
    test_chroma = settings.CHROMA_PATH + "_test_projects"
    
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
async def test_generate_project_from_topic_and_fallback():
    """Valida se o gerador cria mini-projetos de forma resiliente."""
    from app.services.project_service import generate_project_for_topic
    
    project = await generate_project_for_topic(
        topic_id="Regressão Linear",
        lesson_content="Aprender sobre Regressão Linear."
    )
    
    assert project is not None
    assert "project_id" in project
    assert project["title"] == "Predição de Preços de Casas com Regressão Linear"
    assert "Boston Housing" in project["dataset_name"]
    assert project["status"] == "pending"
    assert len(project["objectives"]) > 0


def test_get_active_project_api():
    """Valida se a rota retorna o projeto ativo correto."""
    response = client.get("/api/projects/active")
    assert response.status_code == 200
    data = response.json()
    assert data["active"] is True
    assert data["project"]["title"] == "Predição de Preços de Casas com Regressão Linear"
    assert data["project"]["topic_id"] == "Regressão Linear"


def test_get_suggested_project_generates_new():
    """Valida que sugerir projeto para um novo tópico gera e persiste um novo card."""
    response = client.get("/api/projects/suggested/Regressão Logística")
    assert response.status_code == 200
    project = response.json()
    assert project["topic_id"] == "Regressão Logística"
    assert "Churn" in project["title"]


def test_get_portfolio_empty_initially():
    """Garante que a galeria de portfólio começa limpa para o estudante."""
    response = client.get("/api/projects/portfolio")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 0


def test_complete_project_flow():
    """Valida que o estudante pode submeter um projeto, removendo-o da fila ativa e inserindo no portfólio."""
    # 1. Pega o projeto ativo mais recente (Regressão Logística - ID 2)
    active_res = client.get("/api/projects/active")
    active_data = active_res.json()
    project_id = active_data["project"]["project_id"]
    assert active_data["project"]["topic_id"] == "Regressão Logística"
    
    # 2. Submete a conclusão do projeto ID 2
    payload = {
        "project_id": project_id,
        "student_notes": "Concluí a Regressão Logística avaliando o churn com matriz de confusão!",
        "github_url": "https://github.com/aluno/adsu-logistic-regression"
    }
    response = client.post("/api/projects/complete", json=payload)
    assert response.status_code == 200
    assert response.json()["status"] == "success"
    
    # 3. Garante que o projeto ativo restante agora é a Regressão Linear (ID 1)
    active_res = client.get("/api/projects/active")
    active_data = active_res.json()
    assert active_data["active"] is True
    assert active_data["project"]["topic_id"] == "Regressão Linear"
    
    # 4. Conclui também a Regressão Linear (ID 1) para esvaziar a fila ativa
    payload_2 = {
        "project_id": active_data["project"]["project_id"],
        "student_notes": "Regressão Linear com R2 alto!",
        "github_url": "https://github.com/aluno/adsu-linear-regression"
    }
    response_2 = client.post("/api/projects/complete", json=payload_2)
    assert response_2.status_code == 200
    
    # 5. Garante que agora não há projetos ativos
    active_res_final = client.get("/api/projects/active")
    assert active_res_final.json()["active"] is False
    
    # 6. Garante que ambos os projetos concluídos aparecem no portfólio!
    portfolio_res = client.get("/api/projects/portfolio")
    assert portfolio_res.status_code == 200
    portfolio = portfolio_res.json()
    assert len(portfolio) == 2
    topics = [p["topic_id"] for p in portfolio]
    assert "Regressão Linear" in topics
    assert "Regressão Logística" in topics
