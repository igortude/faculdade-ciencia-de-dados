"""
Aulas curadas das trilhas próprias (Engenharia de IA e Inglês técnico).

O mentor local é um modelo pequeno: em teste ele repetiu frases, ignorou o
glossário e inventou um exercício de pandas num tópico conceitual. Por isso as
aulas destas trilhas são escritas à mão, em markdown, e servidas prontas. O
modelo continua atuando como tutor no chat — onde ele é bom — em vez de autor.

Formato do arquivo: app/content/<curso>/estagio-<N>/<slug-do-topico>.md
O slug é o mesmo usado pelo progresso (minúsculo, sem acento, com hífens).
"""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

CONTENT_DIR = Path(__file__).resolve().parent.parent / "content"

# Trilhas com aula escrita à mão. A de Ciência de Dados continua sendo gerada
# pelo mentor, então não aparece aqui.
CURATED_DIRS: dict[str, Path] = {
    "ai-engineering": CONTENT_DIR / "ai-engineering",
    "technical-english": CONTENT_DIR / "technical-english",
}

# Compatibilidade: código antigo importa AI_CONTENT_DIR/CURATED_COURSE.
CURATED_COURSE = "ai-engineering"
AI_CONTENT_DIR = CURATED_DIRS[CURATED_COURSE]


def topic_slug(topic: str) -> str:
    """Mesmo slug do `normalize_topic_id` do router de aulas."""
    normalized = unicodedata.normalize("NFD", topic)
    normalized = "".join(c for c in normalized if not unicodedata.combining(c))
    normalized = re.sub(r"[^a-z0-9]+", "-", normalized.lower())
    return normalized.strip("-")


def curated_path(course: str, stage: int, topic: str) -> Path | None:
    """Caminho da aula curada, se ela existir para este tópico."""
    raiz = CURATED_DIRS.get(course)
    if raiz is None:
        return None
    path = raiz / f"estagio-{stage}" / f"{topic_slug(topic)}.md"
    return path if path.is_file() else None


def load_curated(course: str, stage: int, topic: str) -> str | None:
    """Markdown da aula curada, ou None quando o tópico ainda não foi escrito."""
    path = curated_path(course, stage, topic)
    return path.read_text(encoding="utf-8") if path else None


def find_curated(course: str, topic: str) -> tuple[int, str] | None:
    """
    (estágio, markdown) da aula curada, procurando em todos os estágios.

    O estágio que vem da tela é só uma pista: ao digitar o tópico no campo livre
    (ou reabrir uma aula antiga) o frontend manda o estágio padrão, que pode não
    ser o da aula. O arquivo é a fonte de verdade.
    """
    raiz = CURATED_DIRS.get(course)
    if raiz is None:
        return None
    nome = f"{topic_slug(topic)}.md"
    for pasta in sorted(raiz.glob("estagio-*")):
        try:
            estagio = int(pasta.name.split("-", 1)[1])
        except (IndexError, ValueError):
            continue
        arquivo = pasta / nome
        if arquivo.is_file():
            return estagio, arquivo.read_text(encoding="utf-8")
    return None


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
