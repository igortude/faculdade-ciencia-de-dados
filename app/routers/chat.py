"""
Rota POST /api/chat
Recebe mensagem e retorna streaming de resposta do Mentor IA via SSE.

Importante: este endpoint passa pelo mentor_service, que injeta o contexto
permanente (quem é o mentor, quem é o aluno, trilha e regras pedagógicas).
Chamar o provedor de modelo direto aqui transforma o mentor em chatbot genérico.
"""
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.mentor_service import stream_mentor_response

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    model: str | None = None
    system_prompt: str | None = None
    history: list[dict] | None = None
    lesson_context: str | None = None
    course: str | None = None


@router.post("/chat")
async def chat_stream(request: ChatRequest):
    """
    Recebe uma mensagem e retorna a resposta do Mentor IA em streaming (SSE).

    Cada chunk tem o formato: "data: <token>\\n\\n"
    Sinal de fim: "data: [DONE]\\n\\n"
    """
    return StreamingResponse(
        stream_mentor_response(
            message=request.message,
            history=request.history,
            lesson_context=request.lesson_context,
            custom_model=request.model,
            extra_system_prompt=request.system_prompt,
            course=request.course,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Desativa buffering no nginx
        },
    )
