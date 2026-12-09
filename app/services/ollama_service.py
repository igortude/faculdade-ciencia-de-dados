"""
Serviço de comunicação com Ollama local.
- list_models(): lista modelos instalados
- stream_chat(): gera resposta streamada token a token
"""
import json
from typing import AsyncGenerator
import httpx

from app.config import settings


async def list_models() -> list[dict]:
    """Retorna lista de modelos disponíveis no Ollama."""
    async with httpx.AsyncClient(timeout=10.0) as client:
        response = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
        response.raise_for_status()
        data = response.json()
        return data.get("models", [])


async def stream_chat(
    message: str,
    model: str | None = None,
    system_prompt: str | None = None,
    history: list[dict] | None = None,
    options: dict | None = None,
) -> AsyncGenerator[str, None]:
    """
    Envia mensagem ao Arena.ai (se selecionado) ou Ollama local,
    fazendo yield de cada token recebido no formato SSE.
    """
    selected_model = model or (settings.ARENA_MODEL if (settings.USE_ARENA_AI and settings.ARENA_API_KEY) else settings.MENTOR_MODEL)

    # Verifica se o modelo solicitado ou padrão é da Arena.ai
    is_arena = (
        bool(settings.ARENA_API_KEY) and (
            settings.USE_ARENA_AI or 
            (model and not any(ext in model for ext in [":latest", ":7b", ":8b", ":6.7b", "nomic-embed", "glm4"]))
        )
    )

    if is_arena:
        history = history or []
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.extend(history)
        messages.append({"role": "user", "content": message})

        headers = {
            "Authorization": f"Bearer {settings.ARENA_API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        }
        payload = {
            "model": selected_model,
            "messages": messages,
            "stream": True,
            "temperature": 0.7,
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                async with client.stream(
                    "POST",
                    f"{settings.ARENA_BASE_URL}/chat/completions",
                    headers=headers,
                    json=payload,
                ) as response:
                    if response.status_code != 200:
                        err_text = await response.aread()
                        err_msg = f"[Erro Arena.ai {response.status_code}]: {err_text.decode('utf-8', errors='ignore')}"
                        yield f"data: {err_msg.replace(chr(10), ' ')}\n\n"
                        yield "data: [DONE]\n\n"
                        return

                    async for line in response.aiter_lines():
                        if not line:
                            continue
                        if line.startswith("data: "):
                            data_str = line[6:].strip()
                            if data_str == "[DONE]":
                                yield "data: [DONE]\n\n"
                                break
                            try:
                                data = json.loads(data_str)
                                token = data.get("choices", [{}])[0].get("delta", {}).get("content", "")
                                if token:
                                    token_escaped = token.replace("\n", "\\n")
                                    yield f"data: {token_escaped}\n\n"
                            except json.JSONDecodeError:
                                continue
            return
        except Exception as e:
            err_msg = f"[Falha Arena.ai]: {str(e)}. Redirecionando para fallback..."
            yield f"data: {err_msg}\n\n"

    # Fallback / Padrão: Ollama local
    local_model = model if (model and ":" in model) else settings.MENTOR_MODEL
    history = history or []

    # Configurações default de runtime do Ollama para profundidade e qualidade
    default_options = {
        "num_ctx": 8192,         # Contexto expandido para 8k tokens
        "temperature": 0.7,      # Balanço ideal entre precisão técnica e criatividade
        "num_predict": 4096,     # Limite de tokens gerados estendido
        "top_p": 0.9,
    }
    if options:
        default_options.update(options)

    # Monta lista de mensagens (suporte a histórico de conversa)
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.extend(history)
    messages.append({"role": "user", "content": message})

    payload = {
        "model": local_model,
        "messages": messages,
        "stream": True,
        "options": default_options,
    }

    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            "POST",
            f"{settings.OLLAMA_BASE_URL}/api/chat",
            json=payload,
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    token = data.get("message", {}).get("content", "")
                    if token:
                        # Escapa quebras de linha para SSE
                        token_escaped = token.replace("\n", "\\n")
                        yield f"data: {token_escaped}\n\n"
                    if data.get("done"):
                        yield "data: [DONE]\n\n"
                        break
                except json.JSONDecodeError:
                    continue


async def generate_full_chat(
    message: str,
    model: str | None = None,
    system_prompt: str | None = None,
    history: list[dict] | None = None,
    options: dict | None = None,
) -> str:
    """
    Envia mensagem via Arena.ai (se ativo) ou Ollama local,
    retornando o conteúdo acumulado completo.
    """
    if settings.USE_ARENA_AI and settings.ARENA_API_KEY:
        history = history or []
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.extend(history)
        messages.append({"role": "user", "content": message})

        headers = {
            "Authorization": f"Bearer {settings.ARENA_API_KEY}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": settings.ARENA_MODEL,
            "messages": messages,
            "stream": False,
            "temperature": 0.7,
        }

        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{settings.ARENA_BASE_URL}/chat/completions",
                headers=headers,
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            return data.get("choices", [{}])[0].get("message", {}).get("content", "")

    model = model or settings.MENTOR_MODEL
    history = history or []

    # Configurações default de runtime do Ollama para profundidade e qualidade
    default_options = {
        "num_ctx": 8192,
        "temperature": 0.7,
        "num_predict": 4096,
        "top_p": 0.9,
    }
    if options:
        default_options.update(options)

    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.extend(history)
    messages.append({"role": "user", "content": message})

    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": default_options,
    }

    accumulated = []
    async with httpx.AsyncClient(timeout=120.0) as client:
        async with client.stream(
            "POST",
            f"{settings.OLLAMA_BASE_URL}/api/chat",
            json=payload,
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line:
                    continue
                try:
                    data = json.loads(line)
                    token = data.get("message", {}).get("content", "")
                    if token:
                        accumulated.append(token)
                    if data.get("done"):
                        break
                except json.JSONDecodeError:
                    continue

    return "".join(accumulated)
