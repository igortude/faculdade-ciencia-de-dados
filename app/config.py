"""
Configurações centrais do ADSU.
Lê variáveis de ambiente com defaults seguros.
"""
import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    MENTOR_MODEL: str = os.getenv("MENTOR_MODEL", "qwen2.5-coder:latest")
    CODER_MODEL: str = os.getenv("CODER_MODEL", "qwen2.5-coder:latest")
    
    # Suporte a Provedores Externos de Alta Velocidade (Arena.ai, OpenCode, OpenAI-compatible)
    ARENA_API_KEY: str = os.getenv("ARENA_API_KEY", "")
    ARENA_BASE_URL: str = os.getenv("ARENA_BASE_URL", "https://api.arena.ai/v1")
    ARENA_MODEL: str = os.getenv("ARENA_MODEL", "gpt-4o-mini")
    USE_ARENA_AI: bool = os.getenv("USE_ARENA_AI", "false").lower() in ("true", "1", "yes")

    TAVILY_API_KEY: str = os.getenv("TAVILY_API_KEY", "")
    CHROMA_PATH: str = os.getenv("CHROMA_PATH", "./data/chroma")
    # Teto do cache de narração (voz das aulas), em MB. O painel do dashboard
    # pode mudar em tempo real; este valor é o padrão de fábrica.
    AUDIO_CACHE_MB: int = int(os.getenv("ADSU_AUDIO_CACHE_MB", "300"))
    # Quantas versões da mesma aula ficam guardadas por tópico e trilha. Ao
    # passar do teto, a mais antiga é apagada para abrir espaço.
    LESSON_VERSIONS_MAX: int = int(os.getenv("ADSU_LESSON_VERSIONS", "5"))
    PORT: int = int(os.getenv("PORT", "8000"))
    ALLOWED_ORIGINS: list = [
        orig.strip()
        for orig in os.getenv(
            "ALLOWED_ORIGINS",
            f"http://localhost:{os.getenv('PORT', '8000')},http://127.0.0.1:{os.getenv('PORT', '8000')}",
        ).split(",")
        if orig.strip()
    ]
    # Nomes aceitos no cabeçalho Host. Bloqueia DNS rebinding: um site externo
    # que aponte o próprio domínio para 127.0.0.1 não consegue falar com a API.
    ALLOWED_HOSTS: list = [
        host.strip()
        for host in os.getenv("ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")
        if host.strip()
    ]


settings = Settings()
