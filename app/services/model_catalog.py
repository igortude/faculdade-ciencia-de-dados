"""
Catálogo de modelos do ADSU.

Centraliza a decisão "este modelo é Arena.ai ou Ollama local?" em um lugar só,
em vez de espalhar heurísticas pelo código. Assim os routers da Arena
(coding-router, claude-coding-router) podem ser escolhidos explicitamente
pelo aluno sem depender de adivinhação pelo nome.
"""
from app.config import settings

# Routers da Arena: escolhem automaticamente o modelo upstream mais adequado.
# Ficam no topo da lista por serem a melhor opção custo/qualidade para estudo.
CURATED_ARENA_ROUTERS: list[dict] = [
    {
        "id": "coding-router-preview",
        "label": "Coding Router (Arena)",
        "description": "Roteia sozinho para o modelo de código mais adequado",
    },
    {
        "id": "claude-coding-router-preview",
        "label": "Claude Coding Router (Arena)",
        "description": "Roteamento na família Claude (tier Opus)",
    },
]

CURATED_ARENA_IDS = {m["id"] for m in CURATED_ARENA_ROUTERS}


def has_arena() -> bool:
    """A Arena só existe se houver chave configurada."""
    return bool(settings.ARENA_API_KEY)


def normalize_model_name(model: str | None) -> str | None:
    """Remove o prefixo explícito 'arena:' usado pelo frontend, se vier."""
    if not model:
        return model
    if model.startswith("arena:"):
        return model[len("arena:"):]
    return model


def is_arena_model(model: str | None) -> bool:
    """
    Decide o provedor de um modelo.

    Regra explícita primeiro (catálogo + prefixo 'arena:'), e só depois a
    heurística antiga como último recurso:
      - modelos do Ollama sempre têm tag, ex.: 'qwen2.5-coder:3b'
      - ids da Arena não usam dois-pontos, ex.: 'coding-router-preview'
    """
    if not model:
        return bool(settings.USE_ARENA_AI and settings.ARENA_API_KEY)

    raw = model
    if raw.startswith("arena:"):
        return True

    if raw in CURATED_ARENA_IDS:
        return True

    # Heurística de compatibilidade: sem ':' é id da Arena.
    return ":" not in raw


def curated_payload() -> list[dict]:
    """Formato pronto para o endpoint /api/models."""
    return [
        {
            "name": m["id"],
            "provider": "arena",
            "label": f"[Arena.ai] {m['label']}",
            "description": m["description"],
            "recommended": True,
            "kind": "router",
            "size": 0,
        }
        for m in CURATED_ARENA_ROUTERS
    ]
