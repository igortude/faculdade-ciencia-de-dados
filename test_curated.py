"""
Testes das aulas curadas da trilha de Engenharia de IA.

O objetivo é impedir aula "meio pronta": se um tópico da trilha não tiver
markdown curado, ou se o markdown não tiver as 9 seções que o frontend usa para
extrair exercícios, o teste falha.
"""
from app.services.courses import AI_ENGINEERING, course_stages
from app.services.curated import (
    curated_path,
    load_curated,
    sse_frames,
    topic_slug,
)

# Seções que o frontend usa para renderizar e extrair exercícios.
NINE_SECTIONS = [
    "## 🎯 Objetivo da Aula",
    "## 💡 Conceito Intuitivo",
    "## 📚 Explicação Técnica",
    "## 💻 Código Comentado",
    "## 📤 Output Esperado",
    "## 🧪 Exercício Guiado",
    "## 🏆 Exercício Independente",
    "## 🔄 Revisão Rápida",
    "## ➡️ Próximo Passo",
]


def test_slug_matches_router_normalization():
    """O slug do arquivo precisa ser igual ao slug do progresso no router."""
    from app.routers.lessons import normalize_topic_id

    exemplos = [
        "O que é um Engenheiro de IA (e o que ele NÃO é)",
        "JSON e saídas estruturadas: fazendo a IA responder em formato fixo",
        "Fundamentos de LLMs: a física do modelo, explicada devagar",
    ]
    for topic in exemplos:
        assert topic_slug(topic) == normalize_topic_id(topic)


def test_every_ai_topic_has_curated_lesson():
    """Nenhum tópico da trilha pode ficar sem aula escrita."""
    faltando = []
    for stage, topics in course_stages(AI_ENGINEERING).items():
        for t in topics:
            if curated_path(AI_ENGINEERING, stage, t["topic"]) is None:
                faltando.append(f"estagio-{stage}/{topic_slug(t['topic'])}.md")
    assert not faltando, "Aulas curadas faltando:\n" + "\n".join(faltando)


def test_curated_lessons_have_nine_sections_and_glossary():
    """Cada aula precisa das 9 seções e de um glossário para iniciante."""
    for stage, topics in course_stages(AI_ENGINEERING).items():
        for t in topics:
            body = load_curated(AI_ENGINEERING, stage, t["topic"])
            assert body, f"Sem conteúdo: {t['topic']}"
            for header in NINE_SECTIONS:
                assert header in body, f"{t['topic']}: falta '{header}'"
            assert "Glossário do módulo" in body, f"{t['topic']}: falta glossário"


def test_data_science_has_no_curated_lessons():
    """A trilha de DS continua sendo gerada pelo mentor, não curada."""
    assert load_curated("data-science", 1, "Variáveis em Python") is None


def test_courses_do_not_share_topic_slugs():
    """
    O progresso é chaveado só pelo slug do tópico. Se as duas trilhas tiverem
    o mesmo slug, concluir uma aula marcaria a outra também.
    """
    from app.services.courses import DATA_SCIENCE

    def slugs(course):
        return {
            topic_slug(t["topic"])
            for topics in course_stages(course).values()
            for t in topics
        }

    colisoes = slugs(DATA_SCIENCE) & slugs(AI_ENGINEERING)
    assert not colisoes, f"Slugs repetidos entre trilhas: {sorted(colisoes)}"


def test_sse_frames_escape_newlines_and_finish():
    """O formato precisa ser o mesmo que o frontend consome."""
    frames = list(sse_frames("# Título\nlinha 2"))
    assert frames[-1] == "data: [DONE]\n\n"
    for frame in frames[:-1]:
        assert frame.startswith("data: ")
        assert frame.endswith("\n\n")
        # Quebra de linha real quebraria o enquadramento do SSE.
        assert "\n" not in frame[:-2]
