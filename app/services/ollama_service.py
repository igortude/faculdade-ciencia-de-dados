"""
Serviço de comunicação com Ollama local.
- list_models(): lista modelos instalados
- stream_chat(): gera resposta streamada token a token
"""
import json
from typing import AsyncGenerator
import httpx

from app.config import settings
from app.services.model_catalog import is_arena_model, normalize_model_name


class ModelUnavailable(RuntimeError):
    """Nenhum provedor de modelo respondeu (Ollama offline / Arena fora)."""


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
    selected_model = normalize_model_name(model) or (
        settings.ARENA_MODEL if (settings.USE_ARENA_AI and settings.ARENA_API_KEY) else settings.MENTOR_MODEL
    )

    # Provedor explícito: catálogo de routers + prefixo 'arena:' + heurística.
    # Se o aluno escolheu um id da Arena mas não há chave, cai no Ollama local.
    if model:
        is_arena = bool(settings.ARENA_API_KEY) and is_arena_model(model)
    else:
        is_arena = bool(settings.USE_ARENA_AI and settings.ARENA_API_KEY)

    if not is_arena and selected_model and ":" not in selected_model:
        selected_model = settings.MENTOR_MODEL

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

        yielded_any = False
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
                                choices = data.get("choices") or []
                                token = choices[0].get("delta", {}).get("content", "") if choices else ""
                                if token:
                                    yielded_any = True
                                    token_escaped = token.replace("\n", "\\n")
                                    yield f"data: {token_escaped}\n\n"
                            except json.JSONDecodeError:
                                continue
            return
        except Exception as e:
            # Se já entregamos tokens, não vale reiniciar a resposta no Ollama.
            if yielded_any:
                yield "data: [DONE]\n\n"
                return
            err_msg = f"[Falha Arena.ai]: {str(e)}. Redirecionando para fallback..."
            yield f"data: {err_msg}\n\n"

    # Fallback / Padrão: Ollama local
    local_model = normalize_model_name(model) if (model and ":" in model) else settings.MENTOR_MODEL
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

    try:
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
    except httpx.ConnectError:
        msg = (
            f"⚠️ Ollama offline em {settings.OLLAMA_BASE_URL}. "
            "Rode: systemctl --user start ollama — ou selecione um modelo da Arena."
        )
        yield f"data: {msg}\n\n"
        yield "data: [DONE]\n\n"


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
    use_arena = bool(settings.ARENA_API_KEY) and (
        is_arena_model(model) if model else settings.USE_ARENA_AI
    )

    if use_arena:
        arena_model = normalize_model_name(model) or settings.ARENA_MODEL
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
            "model": arena_model,
            "messages": messages,
            "stream": False,
            "temperature": 0.7,
        }

        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                resp = await client.post(
                    f"{settings.ARENA_BASE_URL}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                resp.raise_for_status()
                data = resp.json()
                choices = data.get("choices") or []
                if not choices:
                    return ""
                return choices[0].get("message", {}).get("content", "")
        except (httpx.HTTPError, ValueError) as e:
            # Arena fora do ar: continua para o Ollama local em vez de 500.
            print(f"[Arena.ai] falhou ({e}); usando Ollama local")

    model = normalize_model_name(model) if (model and ":" in model) else settings.MENTOR_MODEL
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
    try:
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
    except httpx.ConnectError as e:
        raise ModelUnavailable(
            f"Ollama não respondeu em {settings.OLLAMA_BASE_URL}. "
            "Rode: systemctl --user start ollama"
        ) from e

    return "".join(accumulated)
