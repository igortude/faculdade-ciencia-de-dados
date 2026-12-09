"""
Router do Acervo — material do aluno que alimenta o modelo local.

Endpoints:
  POST   /api/acervo/url       — Baixa e indexa uma página ou PDF público
  POST   /api/acervo/arquivo   — Indexa um arquivo (corpo binário + X-Filename)
  POST   /api/acervo/nota      — Indexa texto colado manualmente
  GET    /api/acervo           — Lista fontes e estatísticas
  GET    /api/acervo/busca     — Busca semântica no acervo
  DELETE /api/acervo/{id}      — Remove uma fonte

O envio de arquivo usa o corpo bruto da requisição (com o nome no header
X-Filename) para não depender de python-multipart.
"""
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field

from app.services.acervo_service import (
    MAX_UPLOAD_BYTES,
    acervo_stats,
    delete_source,
    ingest_document,
    ingest_text,
    ingest_url,
    list_sources,
    search_acervo,
)

router = APIRouter(prefix="/api/acervo", tags=["acervo"])


class UrlRequest(BaseModel):
    url: str = Field(min_length=8, max_length=2048)
    title: str | None = Field(default=None, max_length=200)


class NoteRequest(BaseModel):
    title: str = Field(min_length=2, max_length=200)
    text: str = Field(min_length=40, max_length=400_000)


@router.post("/url")
async def add_url(body: UrlRequest):
    """Baixa uma páginas/PDF público e indexa no acervo."""
    try:
        return await ingest_url(body.url.strip(), title=body.title)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Falha ao baixar a URL: {exc}") from exc


@router.post("/arquivo")
async def add_file(request: Request):
    """
    Indexa um arquivo enviado no corpo bruto.

    O frontend manda `X-Filename` e o conteúdo binário como body.
    """
    filename = request.headers.get("x-filename") or "material.txt"
    try:
        data = await request.body()
    except Exception as exc:
        raise HTTPException(status_code=400, detail="Não consegui ler o arquivo.") from exc

    if not data:
        raise HTTPException(status_code=400, detail="Arquivo vazio.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Arquivo maior que 20 MB.")

    try:
        return ingest_document(filename, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Falha ao indexar o arquivo: {exc}") from exc


@router.post("/nota")
async def add_note(body: NoteRequest):
    """Indexa um trecho colado manualmente (útil quando o site bloqueia coleta)."""
    origin = f"nota:{body.title.strip().lower()}"
    try:
        return ingest_text(
            title=body.title.strip(),
            text=body.text,
            origin=origin,
            kind="nota",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("")
async def list_acervo():
    """Lista as fontes indexadas e o tamanho do acervo."""
    return {"stats": acervo_stats(), "sources": list_sources()}


@router.get("/busca")
async def search(q: str, n: int = 5):
    """Busca semântica no material do aluno."""
    if not q.strip():
        raise HTTPException(status_code=400, detail="Busca vazia.")
    results = search_acervo(q, n_results=n)
    return {"query": q, "results": results, "count": len(results)}


@router.delete("/{source_id}")
async def remove_source(source_id: str):
    """Remove uma fonte do acervo."""
    try:
        removed = delete_source(source_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if not removed:
        raise HTTPException(status_code=404, detail="Fonte não encontrada.")
    return {"removed": True, "source_id": source_id}
