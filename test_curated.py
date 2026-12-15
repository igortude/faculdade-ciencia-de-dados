"""
Testes das aulas curadas (Engenharia de IA e Inglês técnico).

O objetivo é impedir aula "meio pronta": se um tópico da trilha não tiver
markdown curado, ou se o markdown não tiver as 9 seções que o frontend usa para
extrair exercícios, o teste falha.
"""
import pytest

from app.services.courses import (
    AI_ENGINEERING,
    DATA_SCIENCE,
    TECHNICAL_ENGLISH,
    course_stages,
)
from app.services.curated import (
    CURATED_DIRS,
    curated_path,
    find_curated,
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
        "Como ler a documentação em inglês sem traduzir palavra por palavra",
        "Os erros que você vai ver toda semana: KeyError, ValueError e Timeout",
    ]
    for topic in exemplos:
        assert topic_slug(topic) == normalize_topic_id(topic)


@pytest.mark.parametrize("course", sorted(CURATED_DIRS))
def test_every_curated_topic_has_lesson(course):
    """Nenhum tópico de trilha curada pode ficar sem aula escrita."""
    faltando = []
    for stage, topics in course_stages(course).items():
        for t in topics:
            if curated_path(course, stage, t["topic"]) is None:
                faltando.append(f"{course}/estagio-{stage}/{topic_slug(t['topic'])}.md")
    assert not faltando, "Aulas curadas faltando:\n" + "\n".join(faltando)


@pytest.mark.parametrize("course", sorted(CURATED_DIRS))
def test_curated_lessons_have_nine_sections_and_glossary(course):
    """Cada aula precisa das 9 seções e de um glossário para iniciante."""
    for stage, topics in course_stages(course).items():
        for t in topics:
            body = load_curated(course, stage, t["topic"])
            assert body, f"Sem conteúdo: {t['topic']}"
            for header in NINE_SECTIONS:
                assert header in body, f"{t['topic']}: falta '{header}'"
            assert "Glossário do módulo" in body, f"{t['topic']}: falta glossário"


def test_english_lessons_put_translation_beside_the_english():
    """
    A regra da trilha: explicação em português, material em inglês com a
    tradução ao lado. Sem isso, o aluno volta a traduzir palavra por palavra.
    """
    minimo = 4
    for stage, topics in course_stages(TECHNICAL_ENGLISH).items():
        for t in topics:
            body = load_curated(TECHNICAL_ENGLISH, stage, t["topic"])
            pares = body.count("→ *")
            assert pares >= minimo, f"{t['topic']}: só {pares} traduções ao lado (mínimo {minimo})"


def test_data_science_has_no_curated_lessons():
    """A trilha de DS continua sendo gerada pelo mentor, não curada."""
    assert load_curated("data-science", 1, "Variáveis em Python") is None


def test_find_curated_ignores_the_stage_hint():
    """
    Tópico digitado no campo livre chega com o estágio padrão. O arquivo é que
    sabe em qual estágio a aula mora — sem isso a aula curada vira geração do
    modelo (lenta e fora do padrão).
    """
    topico = "Como um LLM funciona sem matemática: tokens, contexto e alucinação"
    estagio_real = next(
        stage
        for stage, topics in course_stages(AI_ENGINEERING).items()
        if any(t["topic"] == topico for t in topics)
    )
    assert load_curated(AI_ENGINEERING, estagio_real + 1, topico) is None

    achado = find_curated(AI_ENGINEERING, topico)
    assert achado is not None
    estagio, corpo = achado
    assert estagio == estagio_real
    assert corpo.startswith("#")


def test_find_curated_returns_none_for_unknown_topic():
    assert find_curated(AI_ENGINEERING, "Tópico que ninguém escreveu") is None
    assert find_curated(DATA_SCIENCE, "Variáveis em Python") is None


def test_courses_do_not_share_topic_slugs():
    """
    O progresso é chaveado só pelo slug do tópico. Se duas trilhas tiverem o
    mesmo slug, concluir uma aula marcaria a outra também.
    """
    def slugs(course):
        return {
            topic_slug(t["topic"])
            for topics in course_stages(course).values()
            for t in topics
        }

    trilhas = [DATA_SCIENCE, AI_ENGINEERING, TECHNICAL_ENGLISH]
    vistos: dict[str, str] = {}
    for curso in trilhas:
        for slug in slugs(curso):
            assert slug not in vistos, f"Slug '{slug}' repetido em {vistos[slug]} e {curso}"
            vistos[slug] = curso


def test_sse_frames_escape_newlines_and_finish():
    """O formato precisa ser o mesmo que o frontend consome."""
    frames = list(sse_frames("# Título\nlinha 2"))
    assert frames[-1] == "data: [DONE]\n\n"
    for frame in frames[:-1]:
        assert frame.startswith("data: ")
        assert frame.endswith("\n\n")
        # Quebra de linha real quebraria o enquadramento do SSE.
        assert "\n" not in frame[:-2]
