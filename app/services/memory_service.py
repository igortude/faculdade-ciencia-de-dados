"""
Serviço de memória usando ChromaDB.
Armazena progresso do aluno, dificuldades, histórico acadêmico e conversas do chat.

Coleções:
- lessons: partes e explicações de aulas estudadas (para RAG)
- chat_memory: mensagens do chat do mentor (para busca semântica)
- difficulties: tópicos onde o aluno demonstrou dificuldade em exercícios
- reviews: cards de revisão espaçada (algoritmo FSRS)
"""
import chromadb
from chromadb.config import Settings as ChromaSettings
from datetime import datetime, timezone
import re
from app.config import settings


_chroma_client = None

def _get_client() -> chromadb.PersistentClient:
    """Retorna cliente ChromaDB com persistência local (Singleton)."""
    global _chroma_client
    if _chroma_client is None:
        _chroma_client = chromadb.PersistentClient(
            path=settings.CHROMA_PATH,
            settings=chromadb.Settings(anonymized_telemetry=False),
        )
    return _chroma_client


def get_chroma_client() -> chromadb.PersistentClient:
    """Acesso público ao cliente ChromaDB (usado pelo acervo)."""
    return _get_client()


def init_collections() -> dict:
    """
    Inicializa todas as coleções necessárias.
    Idempotente — safe para chamar múltiplas vezes.
    
    Returns:
        Dict com referências às coleções criadas/carregadas.
    """
    client = _get_client()

    lessons = client.get_or_create_collection(
        name="lessons",
        metadata={"description": "Partes de aulas geradas para o aluno (para RAG)"},
    )

    chat_memory = client.get_or_create_collection(
        name="chat_memory",
        metadata={"description": "Mensagens trocadas no chat do Mentor (para RAG)"},
    )

    difficulties = client.get_or_create_collection(
        name="difficulties",
        metadata={"description": "Tópicos e exercícios onde o aluno demonstrou dificuldade"},
    )

    reviews = client.get_or_create_collection(
        name="reviews",
        metadata={"description": "Cards de revisão espaçada (algoritmo FSRS)"},
    )

    acervo = client.get_or_create_collection(
        name="acervo",
        metadata={"description": "Material do aluno: PDFs, páginas e notas (RAG)"},
    )

    return {
        "lessons": lessons,
        "chat_memory": chat_memory,
        "difficulties": difficulties,
        "reviews": reviews,
        "acervo": acervo,
    }


# ---------------------------------------------------------------------------
# Lessons / Notas de Aulas (RAG)
# ---------------------------------------------------------------------------

def add_lesson_section(topic_id: str, section_title: str, text: str, semester: int) -> None:
    """
    Adiciona um bloco de texto/seção de uma aula ao banco ChromaDB para RAG.
    
    Args:
        topic_id: ID do tópico da aula (ex: "variáveis-python")
        section_title: Nome da seção (ex: "Conceito Intuitivo")
        text: O texto explicativo da seção
        semester: Semestre do curso (1-4)
    """
    client = _get_client()
    collection = client.get_or_create_collection("lessons")
    
    # Normaliza título de seção para fazer ID único composto
    clean_title = re.sub(r"[^\w\s-]", "", section_title).strip().lower().replace(" ", "_")
    doc_id = f"{topic_id}-{clean_title}"
    
    now = datetime.now(timezone.utc).isoformat()
    
    collection.upsert(
        ids=[doc_id],
        documents=[text],
        metadatas=[{
            "topic_id": topic_id,
            "section_title": section_title,
            "semester": semester,
            "saved_at": now
        }]
    )


def query_lessons(query_text: str, semester: int | None = None, n_results: int = 3) -> list[dict]:
    """
    Faz busca semântica em trechos de aulas anteriores no ChromaDB.
    
    Args:
        query_text: Termo de busca (pergunta do aluno)
        semester: Opcional, filtra pelo semestre
        n_results: Número de trechos relevantes a retornar
        
    Returns:
        Lista de dicionários com trechos relevantes de aulas passadas.
    """
    client = _get_client()
    collection = client.get_or_create_collection("lessons")
    
    where_filter = {}
    if semester is not None:
        where_filter["semester"] = semester
        
    result = collection.query(
        query_texts=[query_text],
        n_results=n_results,
        where=where_filter if where_filter else None
    )
    
    if not result["ids"] or not result["ids"][0]:
        return []
        
    output = []
    for i in range(len(result["ids"][0])):
        output.append({
            "id": result["ids"][0][i],
            "text": result["documents"][0][i],
            "metadata": result["metadatas"][0][i],
            "distance": result["distances"][0][i] if "distances" in result else None
        })
        
    return output


def record_lesson_completed(
    lesson_id: str,
    topic: str,
    semester: int,
    module: str,
    exercise_accuracy: float = 0.0,
) -> None:
    """
    Registra que o aluno concluiu uma aula como um metadado unificado.
    Adicionalmente, indexa no SQLite local.
    """
    client = _get_client()
    collection = client.get_or_create_collection("lessons")

    now = datetime.now(timezone.utc).isoformat()

    collection.upsert(
        ids=[f"completion-{lesson_id}"],
        documents=[f"Conclusão: {topic} — Módulo: {module} — Semestre {semester}"],
        metadatas=[{
            "lesson_id": lesson_id,
            "topic": topic,
            "semester": semester,
            "module": module,
            "exercise_accuracy": exercise_accuracy,
            "completed_at": now,
            "is_completion": True
        }],
    )


# ---------------------------------------------------------------------------
# Chat Memory (Histórico Semântico)
# ---------------------------------------------------------------------------

def add_chat_message(role: str, message: str, semester: int, topic: str | None = None) -> None:
    """
    Registra uma mensagem enviada ou recebida no chat do Mentor para buscas semânticas futuras.
    
    Args:
        role: "user" ou "assistant"
        message: Conteúdo da mensagem
        semester: Semestre ativo no momento da conversa
        topic: Opcional, tópico da aula ativo
    """
    client = _get_client()
    collection = client.get_or_create_collection("chat_memory")
    
    now = datetime.now(timezone.utc)
    msg_id = f"chat-{now.timestamp()}-{role}"
    
    metadata = {
        "role": role,
        "semester": semester,
        "timestamp": now.isoformat()
    }
    if topic:
        metadata["topic"] = topic
        
    collection.add(
        ids=[msg_id],
        documents=[message],
        metadatas=[metadata]
    )


def query_chat_history(query_text: str, n_results: int = 5) -> list[dict]:
    """
    Busca semântica de mensagens antigas da conversa.
    
    Args:
        query_text: A dúvida ou assunto atual do aluno
        n_results: Número de mensagens relevantes a retornar
    """
    client = _get_client()
    collection = client.get_or_create_collection("chat_memory")
    
    result = collection.query(
        query_texts=[query_text],
        n_results=n_results
    )
    
    if not result["ids"] or not result["ids"][0]:
        return []
        
    output = []
    for i in range(len(result["ids"][0])):
        output.append({
            "id": result["ids"][0][i],
            "text": result["documents"][0][i],
            "metadata": result["metadatas"][0][i]
        })
        
    return output


# ---------------------------------------------------------------------------
# Difficulties / Dificuldades
# ---------------------------------------------------------------------------

def record_difficulty(
    topic_id: str,
    topic: str,
    lesson_id: str,
    description: str,
) -> None:
    """Registra uma dificuldade do aluno no banco ChromaDB."""
    client = _get_client()
    collection = client.get_or_create_collection("difficulties")

    now = datetime.now(timezone.utc).isoformat()

    collection.add(
        ids=[topic_id],
        documents=[description],
        metadatas=[{
            "topic": topic,
            "lesson_id": lesson_id,
            "recorded_at": now,
        }],
    )


def get_recent_lessons(limit: int = 5) -> list[dict]:
    """Retorna as N aulas mais recentes marcadas como concluídas."""
    client = _get_client()
    collection = client.get_or_create_collection("lessons")

    # Filtra por registros de conclusão
    result = collection.get(
        where={"is_completion": True},
        include=["metadatas", "documents"]
    )

    if not result["ids"]:
        return []

    items = list(zip(result["ids"], result["metadatas"]))
    items.sort(key=lambda x: x[1].get("completed_at", ""), reverse=True)

    return [meta for _, meta in items[:limit]]


def get_difficulties(topic: str | None = None, limit: int = 10) -> list[dict]:
    """Retorna dificuldades registradas."""
    client = _get_client()
    collection = client.get_or_create_collection("difficulties")

    if topic:
        result = collection.get(
            where={"topic": topic},
            include=["metadatas", "documents"],
        )
    else:
        result = collection.get(include=["metadatas", "documents"])

    if not result["ids"]:
        return []

    items = []
    for i, doc_id in enumerate(result["ids"]):
        items.append({
            "id": doc_id,
            "description": result["documents"][i],
            **result["metadatas"][i],
        })

    return items[:limit]


def get_collection_stats() -> dict:
    """Retorna contagem de documentos por coleção."""
    client = _get_client()
    return {
        "lessons": client.get_or_create_collection("lessons").count(),
        "chat_memory": client.get_or_create_collection("chat_memory").count(),
        "difficulties": client.get_or_create_collection("difficulties").count(),
        "reviews": client.get_or_create_collection("reviews").count(),
        "acervo": client.get_or_create_collection("acervo").count(),
    }


def reset_learning_memory() -> dict:
    """
    Remove o estado de aprendizado do ChromaDB: marcações de conclusão,
    cartões de revisão e dificuldades registradas.

    As seções de aulas já geradas e o acervo de material permanecem.
    """
    client = _get_client()
    removed_completions = 0

    lessons = client.get_or_create_collection("lessons")
    try:
        encontrados = lessons.get(where={"is_completion": True}, include=[])
        ids = encontrados.get("ids") or []
        if ids:
            lessons.delete(ids=ids)
            removed_completions = len(ids)
    except Exception:
        pass

    for nome in ("reviews", "difficulties"):
        colecao = client.get_or_create_collection(nome)
        try:
            encontrados = colecao.get(include=[])
            ids = encontrados.get("ids") or []
            if ids:
                colecao.delete(ids=ids)
        except Exception:
            pass

    return {"completions": removed_completions}
