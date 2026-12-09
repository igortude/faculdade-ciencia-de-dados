"""
Rota POST /api/chat
Recebe mensagem e retorna streaming de resposta do Ollama via SSE.
"""
from fastapi import APIRouter
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.ollama_service import stream_chat
from app.config import settings

router = APIRouter(prefix="/api", tags=["chat"])


class ChatRequest(BaseModel):
    message: str
    model: str | None = None
    system_prompt: str | None = None
    history: list[dict] | None = None


@router.post("/chat")
async def chat_stream(request: ChatRequest):
    """
    Recebe uma mensagem e retorna a resposta do Ollama em streaming (SSE).
    
    O frontend deve usar EventSource ou fetch com ReadableStream para consumir.
    Cada chunk tem o formato: "data: <token>\\n\\n"
    Sinal de fim: "data: [DONE]\\n\\n"
    """
    return StreamingResponse(
        stream_chat(
            message=request.message,
            model=request.model,
            system_prompt=request.system_prompt,
            history=request.history,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # Desativa buffering no nginx
        },
    )
