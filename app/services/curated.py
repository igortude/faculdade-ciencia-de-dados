"""
Aulas curadas da trilha de Engenharia de IA.

O mentor local é um modelo pequeno: em teste ele repetiu frases, ignorou o
glossário e inventou um exercício de pandas num tópico conceitual. Por isso as
aulas desta trilha são escritas à mão, em markdown, e servidas prontas. O modelo
continua atuando como tutor no chat — onde ele é bom — em vez de autor.

Formato do arquivo: app/content/ai-engineering/estagio-<N>/<slug-do-topico>.md
O slug é o mesmo usado pelo progresso (minúsculo, sem acento, com hífens).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"
AI_CONTENT_DIR = CONTENT_DIR / "ai-engineering"

CURATED_COURSE = "ai-engineering"


def topic_slug(topic: str) -> str:
    """Mesmo slug do `normalize_topic_id` do router de aulas."""
    normalized = unicodedata.normalize("NFD", topic)
    normalized = "".join(c for c in normalized if not unicodedata.combining(c))
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized.lower())
    return normalized.strip("-")


def curated_path(course: str, stage: int, topic: str) -> Path | None:
    """Caminho da aula curada, se ela existir para este tópico."""
    if course != CURATED_COURSE:
        return None
    path = AI_CONTENT_DIR / f"estagio-{stage}" / f"{topic_slug(topic)}.md"
    return path if path.is_file() else None


def load_curated(course: str, stage: int, topic: str) -> str | None:
    """Markdown da aula curada, ou None quando o tópico ainda não foi escrito."""
    path = curated_path(course, stage, topic)
    return path.read_text(encoding="utf-8") if path else None


def sse_frames(text: str, chunk_chars: int = 180):
    """
    Fatia o markdown em frames SSE iguais aos do `stream_chat`.

    O frontend espera `data: <trecho>\\n\\n` com quebras de linha escapadas como
    `\\n` literais, e entende `[DONE]` como fim.
    """
    for i in range(0, len(text), chunk_chars):
        piece = text[i : i + chunk_chars].replace("\n", "\\n")
        yield f"data: {piece}\n\n"
    yield "data: [DONE]\n\n"
