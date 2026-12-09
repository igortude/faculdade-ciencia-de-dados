"""
FastAPI Router para o sistema de Revisão Espaçada (FSRS) da ADSU.
Lida com a listagem de cards pendentes, avaliação de facilidade (ratings)
e reagendamento dinâmico FSRS.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime, timezone
from fsrs import Scheduler, Card, Rating

from app.services.database import (
    get_pending_flashcards,
    update_flashcard_fsrs,
    save_flashcard
)

router = APIRouter(prefix="/api", tags=["reviews"])

# Modelos Pydantic
class ReviewSubmitRequest(BaseModel):
    card_id: int = Field(..., description="ID do flashcard revisado")
    rating: int = Field(..., ge=1, le=4, description="Nota FSRS dada pelo aluno (1: Again, 2: Hard, 3: Good, 4: Easy)")

@router.get("/reviews/pending")
async def get_pending_reviews():
    """
    Retorna a lista de flashcards pendentes de revisão hoje (due <= agora em UTC).
    """
    now_utc = datetime.now(timezone.utc).isoformat()
    pending = get_pending_flashcards(now_utc)
    return {
        "count": len(pending),
        "cards": pending
    }

@router.post("/reviews/submit")
async def submit_review(request: ReviewSubmitRequest):
    """
    Recebe a avaliação de um flashcard (Again, Hard, Good, Easy) e
    calcula o novo agendamento FSRS salvando no banco SQLite.
    """
    now_utc = datetime.now(timezone.utc)
    
    # 1. Recupera o card pendente para saber o estado atual FSRS
    # Buscamos de forma resiliente na lista total
    pending_cards = get_pending_flashcards(datetime.max.replace(tzinfo=timezone.utc).isoformat())
    card_data = None
    for c in pending_cards:
        if c["card_id"] == request.card_id:
            card_data = c
            break
            
    if not card_data:
        raise HTTPException(status_code=404, detail="Flashcard não encontrado no banco de dados.")
        
    try:
        # 2. Reconstrói o Card a partir dos parâmetros FSRS originais
        card = Card.from_dict({
            "card_id": card_data["card_id"],
            "state": card_data["state"],
            "step": card_data["step"],
            "stability": card_data["stability"],
            "difficulty": card_data["difficulty"],
            "due": card_data["due"],
            "last_review": card_data["last_review"]
        })
        
        # 3. Inicializa o Scheduler do FSRS
        scheduler = Scheduler()
        
        # Converte o rating numérico (1-4) para o enum Rating FSRS
        rating_enum = Rating(request.rating)
        
        # 4. Calcula o novo agendamento com data UTC ciente de fuso
        updated_card, review_log = scheduler.review_card(card, rating_enum, now_utc)
        
        # 5. Converte para dicionário para facilitar gravação
        updated_dict = updated_card.to_dict()
        
        due_str = updated_card.due.isoformat()
        last_review_str = updated_card.last_review.isoformat() if updated_card.last_review else now_utc.isoformat()
        
        # 6. Salva o agendamento recalculado de volta no SQLite
        update_flashcard_fsrs(
            card_id=request.card_id,
            state=updated_dict.get("state", 0),
            step=updated_dict.get("step", 0),
            stability=updated_dict.get("stability", 0.0),
            difficulty=updated_dict.get("difficulty", 0.0),
            due=due_str,
            last_review=last_review_str
        )
        
        # Retorna o feedback do agendamento (ex: quando será a próxima revisão)
        return {
            "status": "success",
            "message": "FSRS agendamento recalculado com sucesso",
            "next_due": due_str,
            "stability": updated_dict.get("stability", 0.0),
            "state": updated_dict.get("state", 0)
        }
        
    except Exception as e:
        print(f"Erro no processamento FSRS: {e}")
        raise HTTPException(status_code=500, detail=f"Erro interno ao reprocessar agendamento: {str(e)}")
