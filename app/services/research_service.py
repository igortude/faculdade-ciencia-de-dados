"""
Serviço de Pesquisa Web da ADSU usando a API Tavily.
Permite ao Mentor buscar documentação técnica atualizada, artigos e exemplos
do ecossistema de Data Science em tempo real.

Fallback seguro: retorna resultados vazios se a chave de API estiver ausente
ou se a rede estiver indisponível.
"""
import httpx
import logging
from app.config import settings

logger = logging.getLogger("adsu.research")


async def search_web(query: str, max_results: int = 3) -> list[dict]:
    """
    Pesquisa na web usando a API Tavily.

    Args:
        query: Termo de busca (ex: "Pandas read_csv documentation")
        max_results: Número máximo de resultados a retornar

    Returns:
        Lista de dicts com: title, url, content (snippet)
        Retorna lista vazia em caso de falha ou chave ausente.
    """
    api_key = settings.TAVILY_API_KEY

    if not api_key:
        logger.warning("[Research] TAVILY_API_KEY não configurada no .env — pesquisa desabilitada.")
        return []

    payload = {
        "api_key": api_key,
        "query": query,
        "search_depth": "basic",
        "include_answer": True,
        "max_results": max_results,
    }

    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            response = await client.post(
                "https://api.tavily.com/search",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

            results = []

            # Resposta direta do Tavily (resumo gerado pela IA)
            answer = data.get("answer")

            # Resultados individuais
            for item in data.get("results", []):
                results.append({
                    "title": item.get("title", ""),
                    "url": item.get("url", ""),
                    "content": item.get("content", ""),
                })

            # Adiciona a resposta gerada como primeiro resultado se existir
            if answer:
                results.insert(0, {
                    "title": "Resumo da Pesquisa (Tavily AI)",
                    "url": "",
                    "content": answer,
                })

            return results

    except httpx.TimeoutException:
        logger.warning("[Research] Timeout ao acessar a API Tavily. Retornando vazio.")
        return []
    except httpx.HTTPStatusError as e:
        logger.warning(f"[Research] Tavily retornou erro HTTP {e.response.status_code}. Retornando vazio.")
        return []
    except Exception as e:
        logger.warning(f"[Research] Erro inesperado na pesquisa Tavily: {e}. Retornando vazio.")
        return []


def format_research_results(results: list[dict]) -> str:
    """
    Formata os resultados de pesquisa em Markdown para injeção no prompt do LLM.

    Args:
        results: Lista de resultados retornados por search_web

    Returns:
        Texto Markdown formatado com os resultados.
        Retorna string vazia se não houver resultados.
    """
    if not results:
        return ""

    lines = ["**Resultados da Pesquisa Web Atualizada:**\n"]

    for item in results:
        title = item.get("title", "Sem título")
        url = item.get("url", "")
        content = item.get("content", "")

        # Limita o snippet para manter o contexto enxuto
        if len(content) > 300:
            content = content[:300].rsplit(" ", 1)[0] + "..."

        if url:
            lines.append(f"- [{title}]({url}): \"{content}\"")
        else:
            # Resumo do Tavily AI não tem URL
            lines.append(f"- **{title}**: {content}")

    return "\n".join(lines)


def should_trigger_research(message: str) -> bool:
    """
    Heurística para detectar se a mensagem do aluno demanda pesquisa web.

    Retorna True se a mensagem contém indicadores de necessidade de dados frescos
    como documentação, versão específica, erros de biblioteca, etc.
    """
    message_lower = message.lower()

    # Palavras-chave de pesquisa
    research_triggers = [
        "documentação", "documentacao", "docs",
        "versão", "versao", "version",
        "como instalar", "pip install",
        "erro ao usar", "error", "bug",
        "novidades", "atualização", "atualizacao",
        "diferença entre", "comparar",
        "alternativa para", "substituto",
        "pesquisar", "pesquise", "buscar", "busque",
        "o que mudou", "changelog",
        "deprecated", "descontinuado",
        "api oficial", "referência",
    ]

    return any(trigger in message_lower for trigger in research_triggers)
