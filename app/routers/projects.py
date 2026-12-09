"""
ADSU — Alternative Data Science University
Router de Projetos & Portfólio (Fase 6).
"""
import logging
from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from app.services.project_service import generate_project_for_topic
from app.services.database import (
    get_active_project, 
    get_portfolio_projects, 
    complete_project_db
)

logger = logging.getLogger("adsu.router.projects")

router = APIRouter(prefix="/api/projects", tags=["Projetos & Portfolio"])

class CompleteProjectRequest(BaseModel):
    project_id: int
    student_notes: str
    github_url: Optional[str] = None

@router.get("/suggested/{topic_id}")
async def get_suggested_project(topic_id: str):
    """
    Busca ou gera dinamicamente um projeto recomendado para o tópico especificado.
    Caso o projeto já tenha sido gerado anteriormente, retorna o registro pendente.
    """
    try:
        project = await generate_project_for_topic(topic_id=topic_id)
        return project
    except Exception as e:
        logger.error(f"Erro ao obter sugestão de projeto para {topic_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Erro interno ao obter sugestão de projeto: {str(e)}"
        )

@router.get("/active")
async def get_current_active_project():
    """
    Retorna o projeto de portfólio que está pendente no momento.
    """
    try:
        project = get_active_project()
        if not project:
            return {"active": False, "project": None}
        return {"active": True, "project": project}
    except Exception as e:
        logger.error(f"Erro ao buscar projeto ativo: {e}")
        raise HTTPException(
            status_code=500,
            detail="Erro interno ao buscar projeto ativo."
        )

@router.get("/portfolio", response_model=List[Dict[str, Any]])
async def get_student_portfolio():
    """
    Retorna todos os projetos concluídos pelo aluno, que compõem o seu portfólio.
    """
    try:
        portfolio = get_portfolio_projects()
        return portfolio
    except Exception as e:
        logger.error(f"Erro ao buscar portfólio: {e}")
        raise HTTPException(
            status_code=500,
            detail="Erro interno ao buscar portfólio."
        )

@router.post("/complete")
async def complete_project(payload: CompleteProjectRequest):
    """
    Conclui um projeto pendente, salvando as anotações do aluno e o link do GitHub.
    """
    try:
        success = complete_project_db(
            project_id=payload.project_id,
            student_notes=payload.student_notes,
            github_url=payload.github_url
        )
        if not success:
            raise HTTPException(
                status_code=400,
                detail="Projeto não encontrado ou já concluído anteriormente."
            )
        return {"status": "success", "message": "Parabéns! Projeto adicionado ao seu Portfólio ADSU."}
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro ao registrar conclusão do projeto {payload.project_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail="Erro interno ao registrar conclusão do projeto."
        )
