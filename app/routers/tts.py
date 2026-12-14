"""
Leitura das aulas em voz alta.

Endpoints:
  GET  /api/tts/voices  — vozes disponíveis
  GET  /api/tts/available — a aula tem narração?
  GET  /api/tts/warm    — pré-gera o áudio em segundo plano
  GET  /api/tts/lesson  — narra a aula curada direto do servidor (streaming)
  POST /api/tts         — narra um texto qualquer (fallback para aula não curada)
"""
from fastapi import APIRouter, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, Field

from app.services.courses import get_course
from app.services.curated import load_curated
from app.services.tts_service import (
    LIMITE_CARACTERES,
    VOZES,
    VOZ_PADRAO,
    audio_pronto,
    caminho_cache,
    gerar_em_segundo_plano,
    lesson_to_speech_text,
    limpar_cache,
    normalizar_voz,
    stream_audio,
)

router = APIRouter(prefix="/api", tags=["tts"])

CABECALHOS = {
    "Cache-Control": "no-cache",
    "X-Accel-Buffering": "no",
}


class TTSRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=LIMITE_CARACTERES)
    voice: str | None = Field(None, description="francisca | antonio | thalita")


@router.get("/tts/voices")
async def listar_vozes():
    return {
        "voices": [{"id": chave, "label": chave.capitalize()} for chave in VOZES],
        "default": VOZ_PADRAO,
    }


@router.get("/tts/available")
async def narracao_disponivel(
    course: str = Query("data-science"),
    semester: int = Query(0, ge=0, le=10),
    topic: str = Query(..., min_length=2, max_length=300),
):
    """Diz se a aula tem versão narrada, sem gerar áudio nenhum."""
    get_course(course)
    return {"available": bool(load_curated(course, semester, topic))}


@router.get("/tts/warm")
async def preparar_narracao(
    course: str = Query("data-science"),
    semester: int = Query(0, ge=0, le=10),
    topic: str = Query(..., min_length=2, max_length=300),
    voice: str | None = Query(None),
):
    """
    Pré-gera o áudio assim que a aula abre.

    O aluno leva mais tempo lendo o primeiro parágrafo do que o servidor leva
    para sintetizar os primeiros segundos. Quando ele clica em "Ouvir Aula", o
    arquivo normalmente já está pronto.
    """
    get_course(course)
    markdown = load_curated(course, semester, topic)
    if not markdown:
        return {"preparando": False, "motivo": "aula sem versão narrada"}

    texto = lesson_to_speech_text(markdown)
    if not texto:
        return {"preparando": False, "motivo": "aula sem texto falável"}

    voz = normalizar_voz(voice)
    pronto = audio_pronto(texto, voz)
    if not pronto:
        gerar_em_segundo_plano(texto, voz)

    return {
        "preparando": True,
        "pronto": pronto,
        # ~15 caracteres por segundo é a média falada em pt-BR.
        "segundos_estimados": round(len(texto) / 15),
    }


@router.get("/tts/lesson")
async def narrar_aula(
    course: str = Query("data-science"),
    semester: int = Query(0, ge=0, le=10),
    topic: str = Query(..., min_length=2, max_length=300),
    voice: str | None = Query(None),
):
    """
    Narra a aula curada do servidor.

    O navegador toca direto pela URL, então o som começa em ~1 s (streaming) em
    vez de esperar a aula inteira ser gerada. Aulas sem markdown curado devolvem
    404 — o frontend cai no POST /api/tts.
    """
    get_course(course)  # valida a trilha
    markdown = load_curated(course, semester, topic)
    if not markdown:
        raise HTTPException(status_code=404, detail="Esta aula não tem versão narrada.")

    texto = lesson_to_speech_text(markdown)
    if not texto:
        raise HTTPException(status_code=422, detail="A aula não tem texto falável.")

    voz = normalizar_voz(voice)
    cacheado = caminho_cache(texto, voz)
    if cacheado.exists() and cacheado.stat().st_size > 1024:
        return FileResponse(
            cacheado,
            media_type="audio/mpeg",
            headers={"Cache-Control": "public, max-age=31536000, immutable"},
        )

    return StreamingResponse(
        stream_audio(texto, voz),
        media_type="audio/mpeg",
        headers=CABECALHOS,
    )


@router.post("/tts")
async def narrar_texto(request: TTSRequest):
    """Narra qualquer texto. Usado quando a aula não é curada."""
    texto = lesson_to_speech_text(request.text)
    if len(texto) < 20:
        raise HTTPException(status_code=422, detail="Texto insuficiente para narração.")

    voz = normalizar_voz(request.voice)
    cacheado = caminho_cache(texto, voz)
    if cacheado.exists() and cacheado.stat().st_size > 1024:
        return FileResponse(
            cacheado,
            media_type="audio/mpeg",
            headers={"Cache-Control": "public, max-age=31536000, immutable"},
        )

    return StreamingResponse(
        stream_audio(texto, voz),
        media_type="audio/mpeg",
        headers=CABECALHOS,
    )


@router.post("/tts/limpar-cache")
async def limpar(manter_mb: int = Query(300, ge=50, le=5000)):
    """Descarta os áudios mais antigos quando o cache cresce demais."""
    return {"removidos": limpar_cache(manter_mb)}
