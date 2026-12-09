"""
Rota GET /api/models
Retorna lista de modelos Ollama disponíveis.
"""
from fastapi import APIRouter, HTTPException
from app.services.ollama_service import list_models
from app.services.model_catalog import (
    curated_payload,
    has_arena,
    CURATED_ARENA_IDS,
)
from app.config import settings

router = APIRouter(prefix="/api", tags=["models"])


@router.get("/models")
async def get_models():
    """
    Lista todos os modelos disponíveis (Ollama local e Arena.ai se configurada),
    permitindo que o aluno selecione exatamente qual modelo quer como Mentor.

    Os routers da Arena (coding-router, claude-coding-router) vêm primeiro e
    marcados com recommended=true, pois escolhem o modelo upstream sozinhos.
    """
    all_models = []

    # 1. Routers da Arena curados (aparecem primeiro, com destaque)
    if has_arena():
        all_models.extend(curated_payload())

    # 2. Modelos do Ollama local
    try:
        ollama_models = await list_models()
        for m in ollama_models:
            all_models.append({
                "name": m.get("name"),
                "provider": "ollama",
                "label": f"[Ollama] {m.get('name')}",
                "recommended": False,
                "kind": "local",
                "size": m.get("size", 0)
            })
    except Exception as e:
        print(f"Ollama local não respondeu: {e}")

    # 3. Se Arena.ai estiver configurada, puxa a lista dinâmica de modelos remotos
    if has_arena():
        try:
            import httpx
            headers = {
                "Authorization": f"Bearer {settings.ARENA_API_KEY}",
                "User-Agent": "Mozilla/5.0",
            }
            async with httpx.AsyncClient(timeout=8.0) as client:
                res = await client.get(f"{settings.ARENA_BASE_URL}/models", headers=headers)
                if res.status_code == 200:
                    arena_data = res.json()
                    seen = set(CURATED_ARENA_IDS)
                    for m in arena_data.get("data", []):
                        m_id = m.get("id")
                        if not m_id or m_id in seen:
                            continue
                        seen.add(m_id)
                        all_models.append({
                            "name": m_id,
                            "provider": "arena",
                            "label": f"[Arena.ai] {m_id}",
                            "recommended": False,
                            "kind": m.get("arena_type", "model"),
                            "size": 0
                        })
        except Exception as e:
            print(f"Erro ao buscar modelos Arena.ai: {e}")

    return {
        "models": all_models,
        "default_mentor": settings.ARENA_MODEL if (settings.USE_ARENA_AI and settings.ARENA_API_KEY) else settings.MENTOR_MODEL,
        "default_coder": settings.CODER_MODEL,
        "use_arena": settings.USE_ARENA_AI,
        "arena_available": has_arena(),
    }
