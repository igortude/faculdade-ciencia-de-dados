"""
Router FastAPI para aulas, exercícios, pesquisa e progresso — ADSU Fase 4

Endpoints:
  POST /api/lesson/generate    — Gera aula completa em 9 seções (SSE)
  POST /api/lesson/versions    — Guarda uma versão da aula
  GET  /api/lesson/versions    — Lista as versões guardadas de um tópico
  GET  /api/lesson/versions/{id} — Abre uma versão guardada
  DELETE /api/lesson/versions/{id} — Apaga uma versão guardada
  POST /api/lesson/chat        — Chat contextualizado na aula (SSE)
  GET  /api/lesson/topics      — Lista tópicos sugeridos por semestre
  POST /api/lesson/complete    — Marca aula como concluída
  GET  /api/lesson/search-notes — Busca semântica nas notas de estudo
  POST /api/exercise/validate  — Valida resposta do aluno
  POST /api/exercise/hint      — Gera dica parcial sem revelar resposta
  POST /api/exercise/discuss   — Dúvidas sobre a correção recebida
  GET  /api/research           — Pesquisa web via Tavily
  GET  /api/student/progress   — Progresso do aluno
  GET  /api/student/suggest-next — Sugere próximo tópico de estudo
"""
from fastapi import APIRouter, BackgroundTasks, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.config import settings

from app.services.quiz_service import generate_flashcards_for_lesson
from app.services.mentor_service import (
    generate_lesson_stream,
    stream_mentor_response,
    validate_exercise_answer,
    generate_hint,
    discuss_exercise_correction,
)
from app.services.lesson_generator import SUGGESTED_TOPICS
from app.services.courses import (
    course_stages,
    course_total_topics,
    get_course,
    iter_course_topics,
    list_courses,
)
from app.services.database import (
    mark_lesson_completed,
    get_completed_lessons,
    get_student_profile,
    save_lesson_version,
    list_lesson_versions,
    get_lesson_version,
    delete_lesson_version,
)
from app.services.memory_service import (
    add_lesson_section,
    query_lessons,
    record_difficulty,
)
from app.services.research_service import (
    search_web,
    format_research_results,
)

router = APIRouter(prefix="/api", tags=["lessons", "exercises", "research", "student"])

import unicodedata
import re

def normalize_topic_id(topic_name: str) -> str:
    """Normaliza o nome do tópico para formato slug compatível com o frontend."""
    normalized = unicodedata.normalize('NFD', topic_name)
    normalized = "".join([c for c in normalized if not unicodedata.combining(c)])
    normalized = normalized.lower()
    normalized = re.sub(r'[^a-z0-9]+', '-', normalized)
    normalized = normalized.strip('-')
    return normalized


# ---------------------------------------------------------------------------
# Schemas (Pydantic models)
# ---------------------------------------------------------------------------

class LessonGenerateRequest(BaseModel):
    topic: str = Field(..., min_length=2, description="Tópico da aula a ser gerada")
    semester: int = Field(1, ge=0, description="Semestre (DS) ou estágio (Engenharia de IA)")
    module: int = Field(1, ge=1, description="Módulo dentro do semestre/estágio")
    force_coder: bool = Field(False, description="Forçar uso do modelo especialista em código")
    model: str | None = Field(None, description="Modelo do mentor customizado")
    course: str = Field("data-science", description="Trilha: data-science | ai-engineering")
    variante: int = Field(
        0,
        ge=0,
        le=50,
        description="0 = primeira aula; >0 = nova explicação do mesmo tópico",
    )


class LessonVersionRequest(BaseModel):
    topic: str = Field(..., min_length=2, description="Tópico da aula")
    course: str = Field("data-science", description="Trilha da aula")
    semester: int = Field(1, ge=0, description="Semestre (DS) ou estágio (IA)")
    module: int = Field(1, ge=1, description="Módulo dentro do semestre/estágio")
    content: str = Field(..., min_length=200, description="Markdown completo da aula")
    model: str | None = Field(None, description="Modelo que gerou a aula")


class LessonChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Mensagem do aluno")
    lesson_context: str | None = Field(None, description="Contexto da aula atual")
    history: list[dict] | None = Field(None, description="Histórico de conversa")
    force_coder: bool = Field(False, description="Forçar uso do modelo de código")
    model: str | None = Field(None, description="Modelo do mentor customizado")
    course: str | None = Field(None, description="Trilha: data-science | ai-engineering")


class ExerciseValidateRequest(BaseModel):
    exercise: str = Field(..., description="Enunciado do exercício")
    student_answer: str = Field(..., min_length=1, description="Resposta submetida pelo aluno")
    expected_concept: str = Field(..., description="Conceito esperado para avaliação semântica")
    is_complement: bool = Field(False, description="A resposta é uma revisão após a correção")
    model: str | None = Field(None, description="Modelo do mentor customizado")
    course: str | None = Field(None, description="Trilha: data-science | ai-engineering")


class ExerciseHintRequest(BaseModel):
    exercise: str = Field(..., description="Enunciado do exercício")
    student_answer: str | None = Field(None, description="Tentativa atual do aluno (opcional)")
    model: str | None = Field(None, description="Modelo do mentor customizado")
    course: str | None = Field(None, description="Trilha: data-science | ai-engineering")


class ExerciseDiscussRequest(BaseModel):
    exercise: str = Field(..., description="Enunciado do exercício")
    student_answer: str = Field(..., min_length=1, description="Resposta que foi corrigida")
    expected_concept: str = Field(..., description="Conceito esperado da correção")
    correct: bool = Field(..., description="Resultado da correção")
    correction: str | None = Field(None, description="Feedback e explicação que o aluno recebeu")
    question: str = Field(..., min_length=2, description="Dúvida do aluno sobre a correção")
    model: str | None = Field(None, description="Modelo do mentor customizado")
    course: str | None = Field(None, description="Trilha: data-science | ai-engineering")


class LessonCompleteRequest(BaseModel):
    topic_id: str = Field(..., description="ID do tópico concluído")
    score: int = Field(100, ge=0, le=100, description="Nota de performance (0-100)")
    lesson_sections: dict | None = Field(None, description="Seções da aula para indexar no ChromaDB")
    semester: int = Field(1, ge=0, description="Semestre (DS) ou estágio (Engenharia de IA)")
    course: str = Field("data-science", description="Trilha do tópico")


class ResetRequest(BaseModel):
    confirm: str = Field(..., description='Confirmação literal: "ZERAR"')


# ---------------------------------------------------------------------------
# Endpoints de Aulas
# ---------------------------------------------------------------------------

@router.post("/lesson/generate")
async def generate_lesson(request: LessonGenerateRequest):
    """
    Gera aula completa em 9 seções estruturadas via streaming SSE.
    
    O frontend consome com fetch + ReadableStream ou EventSource.
    Cada chunk: "data: <token>\n\n"
    Sinal de fim: "data: [DONE]\n\n"
    """
    return StreamingResponse(
        generate_lesson_stream(
            topic=request.topic,
            semester=request.semester,
            module=request.module,
            force_coder=request.force_coder,
            custom_model=request.model,
            course=request.course,
            variante=request.variante,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.post("/lesson/versions")
async def save_version(request: LessonVersionRequest):
    """
    Guarda o markdown de uma aula para o aluno poder voltar a ela depois.

    O frontend chama ao terminar o streaming. Texto idêntico ao da última
    versão do mesmo tópico é reaproveitado (não cria cópia) e as versões mais
    antigas são podadas ao passar do teto configurado.
    """
    topic_id = normalize_topic_id(request.topic)
    version = save_lesson_version(
        topic_id=topic_id,
        topic=request.topic,
        course=request.course,
        semester=request.semester,
        module=request.module,
        content=request.content,
        model=request.model,
    )
    return {
        "version": version,
        "total": len(list_lesson_versions(topic_id, request.course)),
    }


@router.get("/lesson/versions")
async def get_versions(topic: str, course: str = "data-science"):
    """Lista as versões guardadas de um tópico (sem o markdown completo)."""
    topic_id = normalize_topic_id(topic)
    versoes = list_lesson_versions(topic_id, course)
    return {
        "topic_id": topic_id,
        "course": course,
        "total": len(versoes),
        "max": max(1, int(settings.LESSON_VERSIONS_MAX)),
        "versions": versoes,
    }


@router.get("/lesson/versions/{version_id}")
async def get_version(version_id: int):
    """Conteúdo completo de uma versão guardada."""
    version = get_lesson_version(version_id)
    if version is None:
        raise HTTPException(status_code=404, detail="Versão não encontrada")
    return version


@router.delete("/lesson/versions/{version_id}")
async def remove_version(version_id: int):
    """Apaga uma versão guardada."""
    if not delete_lesson_version(version_id):
        raise HTTPException(status_code=404, detail="Versão não encontrada")
    return {"deleted": True, "id": version_id}


@router.post("/lesson/chat")
async def lesson_chat(request: LessonChatRequest):
    """
    Chat contextualizado na aula atual via streaming SSE.
    Injeta contexto da aula no system prompt quando fornecido.
    """
    return StreamingResponse(
        stream_mentor_response(
            message=request.message,
            history=request.history,
            force_coder=request.force_coder,
            lesson_context=request.lesson_context,
            custom_model=request.model,
            course=request.course,
        ),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/courses")
async def get_courses():
    """Lista as trilhas disponíveis (Ciência de Dados e Engenharia de IA)."""
    return {"courses": list_courses(), "default": "data-science"}


@router.get("/lesson/topics")
async def get_suggested_topics(semester: int | None = None, course: str | None = None):
    """
    Retorna a grade de tópicos de uma trilha, organizada por estágio/semestre.

    Query params:
      ?course=data-science | ai-engineering  (default: data-science)
      ?semester=N                            (filtra um estágio/semestre)
    """
    stages = course_stages(course)
    course_def = get_course(course)

    if semester is not None and semester in stages:
        return {
            "course": course_def["id"],
            "topics": {str(semester): stages[semester]},
            "total": len(stages[semester]),
        }

    return {
        "course": course_def["id"],
        "title": course_def["title"],
        "stage_label": course_def["stage_label"],
        "stage_titles": {str(k): v for k, v in course_def["stage_titles"].items()},
        "topics": {str(k): v for k, v in stages.items()},
        "total": sum(len(v) for v in stages.values()),
    }


@router.post("/lesson/complete")
async def complete_lesson(request: LessonCompleteRequest, background_tasks: BackgroundTasks):
    """
    Marca uma aula como concluída, indexa suas seções no ChromaDB para RAG,
    e gera/agenda automaticamente flashcards FSRS em segundo plano.
    
    Returns: { status, streak }
    """
    # Normaliza o topic_id para ser consistente com o catálogo (slug)
    topic_id = normalize_topic_id(request.topic_id)

    # Salva no SQLite
    streak = mark_lesson_completed(topic_id, request.score)

    # Indexa seções da aula no ChromaDB para busca futura (se fornecidas)
    if request.lesson_sections:
        for section_title, text in request.lesson_sections.items():
            if text and len(text.strip()) > 20:
                add_lesson_section(
                    topic_id=topic_id,
                    section_title=section_title,
                    text=text.strip(),
                    semester=request.semester,
                )
        
        # Agenda a geração de flashcards no background para resposta imediata da API
        background_tasks.add_task(
            generate_flashcards_for_lesson,
            topic_id,
            request.lesson_sections
        )

    return {"status": "success", "streak": streak}


@router.get("/lesson/search-notes")
async def search_notes(q: str, semester: int | None = None, n: int = 5):
    """
    Busca semântica nas notas de estudo do aluno indexadas no ChromaDB.
    
    Query params:
      q: Texto de busca
      semester: Filtrar por semestre (opcional)
      n: Número de resultados (padrão 5)
    """
    results = query_lessons(query_text=q, semester=semester, n_results=n)
    return {"query": q, "results": results, "count": len(results)}


# ---------------------------------------------------------------------------
# Endpoints de Exercícios
# ---------------------------------------------------------------------------

@router.post("/exercise/validate")
async def validate_answer(request: ExerciseValidateRequest):
    """
    Avalia a resposta do aluno de forma semântica via qwen3:8b.
    
    Returns JSON: { correct, feedback, explanation, hint }
    Também registra dificuldades no ChromaDB se a resposta estiver incorreta.
    """
    result = await validate_exercise_answer(
        exercise=request.exercise,
        student_answer=request.student_answer,
        expected_concept=request.expected_concept,
        custom_model=request.model,
        course=request.course,
        complement=request.is_complement,
    )

    # Registra dificuldade no ChromaDB se incorreto
    if not result.get("correct", True):
        try:
            import hashlib
            diff_id = hashlib.md5(
                f"{request.exercise}-{request.student_answer}".encode()
            ).hexdigest()[:12]
            record_difficulty(
                topic_id=f"diff-{diff_id}",
                topic=request.expected_concept,
                lesson_id=request.expected_concept,
                description=f"Exercício: {request.exercise[:100]} | "
                            f"Resposta: {request.student_answer[:100]} | "
                            f"Feedback: {result.get('explanation', '')}",
            )
        except Exception:
            pass  # Não falhar se ChromaDB tiver problema

    return result


@router.post("/exercise/hint")
async def get_hint(request: ExerciseHintRequest):
    """
    Gera dica parcial para o exercício sem revelar a resposta completa.
    
    Returns JSON: { hint }
    """
    result = await generate_hint(
        exercise=request.exercise,
        student_answer=request.student_answer,
        custom_model=request.model,
        course=request.course,
    )
    return result


@router.post("/exercise/discuss")
async def discuss_correction(request: ExerciseDiscussRequest):
    """
    Responde dúvidas do aluno sobre uma correção já recebida.

    O aluno pergunta por que errou, pede um exemplo ou quer complementar o
    conceito; a resposta usa o enunciado, a resposta dele e a correção como
    contexto.

    Returns JSON: { answer }
    """
    return await discuss_exercise_correction(
        exercise=request.exercise,
        student_answer=request.student_answer,
        expected_concept=request.expected_concept,
        correct=request.correct,
        correction=request.correction,
        question=request.question,
        custom_model=request.model,
        course=request.course,
    )


# ---------------------------------------------------------------------------
# Endpoints de Pesquisa Web (Tavily)
# ---------------------------------------------------------------------------

@router.get("/research")
async def research(q: str, max_results: int = 3):
    """
    Pesquisa na web usando a API Tavily.
    
    Query params:
      q: Termo de busca
      max_results: Número máximo de resultados (padrão 3)
    
    Returns JSON: { query, results, formatted }
    """
    results = await search_web(query=q, max_results=max_results)
    formatted = format_research_results(results)
    return {"query": q, "results": results, "formatted": formatted}


# ---------------------------------------------------------------------------
# Endpoints de Progresso do Aluno
# ---------------------------------------------------------------------------

@router.get("/student/progress")
async def student_progress(course: str | None = None):
    """
    Retorna o progresso real do aluno para uma trilha, com base no SQLite.

    Query param: ?course=data-science | ai-engineering (default: data-science)

    Returns JSON com: completed_lessons, total_topics, percentage, streak,
    profile, by_semester
    """
    completed = get_completed_lessons()
    profile = get_student_profile()

    stages = course_stages(course)
    total_topics = course_total_topics(course)
    completed_ids = {lesson["topic_id"] for lesson in completed}

    # Só conta aulas que pertencem a esta trilha (slugs são únicos por curso).
    course_ids = {
        normalize_topic_id(t.get("topic", ""))
        for topics in stages.values()
        for t in topics
    }
    completed_in_course = [c for c in completed if c["topic_id"] in course_ids]

    by_semester = {}
    for sem_num, topics in stages.items():
        sem_completed = sum(1 for t in topics if normalize_topic_id(t.get("topic", "")) in completed_ids)
        by_semester[str(sem_num)] = {
            "total": len(topics),
            "completed": sem_completed,
            "percentage": round(sem_completed / len(topics) * 100, 1) if topics else 0,
        }

    return {
        "course": get_course(course)["id"],
        "completed_lessons": completed_in_course,
        "total_topics": total_topics,
        "completed_count": len(completed_in_course),
        "percentage": round(len(completed_in_course) / total_topics * 100, 1) if total_topics else 0,
        "streak": profile.get("study_streak", 0),
        "profile": profile,
        "by_semester": by_semester,
    }


@router.post("/student/reset")
async def reset_progress(body: ResetRequest):
    """
    Zera o progresso de estudo (aulas, flashcards, streak e aula atual).

    Exige a confirmação literal "ZERAR" no corpo. O perfil pessoal, o portfólio
    e o acervo de material são preservados.
    """
    if body.confirm.strip().upper() != "ZERAR":
        raise HTTPException(status_code=400, detail='Envie {"confirm": "ZERAR"} para confirmar.')

    from app.services.database import reset_student_progress
    from app.services.memory_service import reset_learning_memory

    sqlite_result = reset_student_progress()
    chroma_result = reset_learning_memory()
    return {"reset": True, **sqlite_result, **chroma_result}


@router.get("/student/suggest-next")
async def suggest_next_topic(course: str | None = None):
    """
    Analisa aulas concluídas e sugere o próximo tópico da trilha escolhida.

    Query param: ?course=data-science | ai-engineering (default: data-science)
    Segue a ordem natural dos estágios/semestres e módulos.
    """
    completed = get_completed_lessons()
    completed_ids = {lesson["topic_id"] for lesson in completed}

    # Percorre a trilha em ordem e retorna o primeiro tópico não concluído.
    for stage_num, topic in iter_course_topics(course):
        topic_id = normalize_topic_id(topic.get("topic", ""))
        if topic_id not in completed_ids:
            return {
                "found": True,
                "semester": stage_num,
                "course": get_course(course)["id"],
                "topic": topic,
            }

    # Todos concluídos!
    return {
        "found": False,
        "course": get_course(course)["id"],
        "message": "Parabéns! Você concluiu todos os tópicos desta trilha! 🎉",
    }


class CodeExecutionRequest(BaseModel):
    code: str = Field(..., description="Código Python a ser executado")


@router.post("/code/execute")
async def run_code(req: CodeExecutionRequest):
    """
    Executa código Python do aluno em sandbox local e devolve a saída do terminal.
    """
    from app.services.code_runner import execute_python_code
    result = await execute_python_code(req.code)
    return result
