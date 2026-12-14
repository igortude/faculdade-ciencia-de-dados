"""
Registro de trilhas (cursos) da ADSU.

A ADSU nasceu como universidade pessoal de **Ciência de Dados**. Agora ela
também hospeda uma segunda trilha, **Engenharia de IA**, adaptada para quem
nunca estudou IA — baseada no roadmap open source
`caio-moliveira/ai-engineer-roadmap`.

Cada trilha é uma grade `{estágio: [tópicos]}`. Para Ciência de Dados o
"estágio" é o semestre (1-4). Para Engenharia de IA, o estágio 0 é a Fundação
(nivelamento para leigo) e o estágio 1 é o Bloco 1 do roadmap.

O resto do app trata os dois casos igual: cada curso tem estágios numerados e
cada tópico tem `{topic, module, icon}`. O parâmetro `course` — com default
"data-science" — escolhe a grade, sem mudar o comportamento antigo.
"""
from __future__ import annotations

from app.services.lesson_generator import SUGGESTED_TOPICS

DATA_SCIENCE = "data-science"
AI_ENGINEERING = "ai-engineering"
DEFAULT_COURSE = DATA_SCIENCE


# ---------------------------------------------------------------------------
# Engenharia de IA — trilha para iniciante
# ---------------------------------------------------------------------------
# Os títulos são deliberadamente em linguagem acessível: o material original do
# roadmap assume base de engenharia, então aqui cada módulo vira uma aula que
# começa pela intuição, antes do jargão.
AI_ENGINEERING_TOPICS: dict[int, list[dict]] = {
    # Estágio 0 — Fundação: nivelar o leigo antes do primeiro bloco técnico.
    0: [
        {"topic": "O que é um Engenheiro de IA (e o que ele NÃO é)", "module": 1, "icon": "🧭"},
        {"topic": "Como um LLM funciona sem matemática: tokens, contexto e alucinação", "module": 1, "icon": "🧩"},
        {"topic": "Python moderno para IA: ambiente, tipos e organização do código", "module": 2, "icon": "🐍"},
        {"topic": "O que é uma API e por que a IA conversa por HTTP", "module": 2, "icon": "🔌"},
        {"topic": "JSON e saídas estruturadas: fazendo a IA responder em formato fixo", "module": 3, "icon": "📦"},
        {"topic": "Bancos de dados e bancos vetoriais: onde a IA guarda o que sabe", "module": 3, "icon": "🗄️"},
    ],
    # Estágio 1 — Bloco 1 do roadmap: Fundamentos da Engenharia de IA.
    1: [
        {"topic": "A profissão de Engenheiro de IA: o dia a dia e o mercado", "module": 1, "icon": "💼"},
        {"topic": "Fundamentos de LLMs: a física do modelo, explicada devagar", "module": 2, "icon": "🤖"},
        {"topic": "Python moderno para IA na prática: async, tipagem e arquitetura", "module": 3, "icon": "⚙️"},
        {"topic": "FastAPI: seu primeiro backend de IA que responde em HTTP", "module": 4, "icon": "🚀"},
        {"topic": "Modelagem de dados: contratos e saídas estruturadas com JSON Schema", "module": 5, "icon": "📐"},
        {"topic": "SQL + bancos vetoriais: armazenamento híbrido na prática", "module": 6, "icon": "🧱"},
    ],
}


COURSES: dict[str, dict] = {
    DATA_SCIENCE: {
        "id": DATA_SCIENCE,
        "title": "Ciência de Dados",
        "subtitle": "Do zero ao primeiro modelo — 4 semestres",
        "pedagogy": "default",
        "stage_label": "Semestre",
        "stage_titles": {n: f"{n}º semestre" for n in SUGGESTED_TOPICS},
        "stages": SUGGESTED_TOPICS,
    },
    AI_ENGINEERING: {
        "id": AI_ENGINEERING,
        "title": "Engenharia de IA",
        "subtitle": "Trilha para iniciantes, baseada no AI Engineer Roadmap",
        "pedagogy": "beginner_ai",
        "stage_label": "Estágio",
        "stage_titles": {
            0: "Fundação: nivelamento para começar",
            1: "Bloco 1: Fundamentos da Engenharia de IA",
        },
        "stages": AI_ENGINEERING_TOPICS,
    },
}


def get_course(course_id: str | None) -> dict:
    """Retorna a definição da trilha. Cursos desconhecidos caem no default."""
    return COURSES.get(course_id or DEFAULT_COURSE, COURSES[DEFAULT_COURSE])


def course_stages(course_id: str | None) -> dict[int, list[dict]]:
    """Grade `{estágio: [tópicos]}` da trilha escolhida."""
    return get_course(course_id)["stages"]


def course_total_topics(course_id: str | None) -> int:
    return sum(len(v) for v in course_stages(course_id).values())


def iter_course_topics(course_id: str | None):
    """Percorre (estágio, tópico) em ordem de estágio e de lista."""
    for stage in sorted(course_stages(course_id).keys()):
        for topic in course_stages(course_id)[stage]:
            yield stage, topic


def list_courses() -> list[dict]:
    """Resumo das trilhas disponíveis, para o seletor da interface."""
    out = []
    for course in COURSES.values():
        out.append(
            {
                "id": course["id"],
                "title": course["title"],
                "subtitle": course["subtitle"],
                "stage_label": course["stage_label"],
                "total_topics": sum(len(v) for v in course["stages"].values()),
            }
        )
    return out
