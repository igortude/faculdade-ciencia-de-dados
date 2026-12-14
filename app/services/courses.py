"""
Registro de trilhas (cursos) da ADSU.

A ADSU nasceu como universidade pessoal de **Ciência de Dados**. Hoje é uma
universidade pessoal de IA, dados e inglês técnico, e hospeda três trilhas:
**Ciência de Dados**, **Engenharia de IA** (adaptada para quem nunca estudou IA,
baseada no roadmap open source `caio-moliveira/ai-engineer-roadmap`) e
**Inglês técnico**, que ensina a ler documentação, entender erros e escrever em
inglês no contexto de IA.

Cada trilha é uma grade `{estágio: [tópicos]}`. Para Ciência de Dados o
"estágio" é o semestre (1-4). Para Engenharia de IA, o estágio 0 é a Fundação
(nivelamento para leigo), o estágio 1 é o Python que a IA exige e o estágio 2 é
o Bloco 1 do roadmap.

O resto do app trata os dois casos igual: cada curso tem estágios numerados e
cada tópico tem `{topic, module, icon}`. O parâmetro `course` — com default
"data-science" — escolhe a grade, sem mudar o comportamento antigo.
"""
from __future__ import annotations

from app.services.lesson_generator import SUGGESTED_TOPICS

DATA_SCIENCE = "data-science"
AI_ENGINEERING = "ai-engineering"
TECHNICAL_ENGLISH = "technical-english"
DEFAULT_COURSE = DATA_SCIENCE

# Trilhas com aula escrita à mão (e, por isso, com professor melhor no chat:
# o modelo pequeno inventa demais nesses assuntos).
TRILHAS_CURADAS = {AI_ENGINEERING, TECHNICAL_ENGLISH}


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
        {"topic": "Prompt engineering como programação: template, exemplos e teste", "module": 2, "icon": "✍️"},
        {"topic": "O que é uma API e por que a IA conversa por HTTP", "module": 2, "icon": "🔌"},
        {"topic": "JSON e saídas estruturadas: fazendo a IA responder em formato fixo", "module": 3, "icon": "📦"},
        {"topic": "Bancos de dados e bancos vetoriais: onde a IA guarda o que sabe", "module": 3, "icon": "🗄️"},
    ],
    # Estágio 1 — Python: a linguagem que todo o resto do curso usa. Ordem de
    # aprendizado, não de referência: cada aula só usa o que a anterior ensinou.
    1: [
        {"topic": "Python moderno para IA: ambiente, tipos e organização do código", "module": 1, "icon": "🐍"},
        {"topic": "Coleções em Python: listas, dicionários, tuplas e sets", "module": 1, "icon": "📦"},
        {"topic": "Controle de fluxo: if, for, while e comprehensions", "module": 1, "icon": "🔀"},
        {"topic": "Funções: parâmetros, retorno, escopo e argumentos nomeados", "module": 1, "icon": "🧩"},
        {"topic": "Erros e exceções: escrevendo código que não quebra calado", "module": 2, "icon": "🧯"},
        {"topic": "Arquivos, JSON e HTTP: lendo e escrevendo dados reais", "module": 2, "icon": "🗂️"},
        {"topic": "Classes, dataclasses e módulos: dando forma ao dado", "module": 3, "icon": "🏗️"},
        {"topic": "Python moderno para IA na prática: async, tipagem e arquitetura", "module": 3, "icon": "⚙️"},
        {"topic": "Testes com pytest e o projeto do estágio de Python", "module": 4, "icon": "✅"},
    ],
    # Estágio 2 — Bloco 1 do roadmap: Fundamentos da Engenharia de IA.
    2: [
        {"topic": "A profissão de Engenheiro de IA: o dia a dia e o mercado", "module": 1, "icon": "💼"},
        {"topic": "Fundamentos de LLMs: a física do modelo, explicada devagar", "module": 2, "icon": "🤖"},
        {"topic": "Engenheiro de software com IA: spec, revisão e teste", "module": 3, "icon": "🧑‍💻"},
        {"topic": "FastAPI: seu primeiro backend de IA que responde em HTTP", "module": 4, "icon": "🚀"},
        {"topic": "Modelagem de dados: contratos e saídas estruturadas com JSON Schema", "module": 5, "icon": "📐"},
        {"topic": "SQL + bancos vetoriais: armazenamento híbrido na prática", "module": 6, "icon": "🧱"},
    ],
}


# ---------------------------------------------------------------------------
# Inglês técnico — ler documentação, ler erro e escrever
# ---------------------------------------------------------------------------
# A aula é em português (explicar em língua nativa é o que destrava), mas todo
# o material de estudo — trechos de doc, mensagens de erro, prompts — aparece em
# inglês com a tradução ao lado. Sem isso, o aluno traduz palavra por palavra e
# desiste na primeira doc.
TECHNICAL_ENGLISH_TOPICS: dict[int, list[dict]] = {
    1: [
        {
            "topic": "Como ler a documentação em inglês sem traduzir palavra por palavra",
            "module": 1,
            "icon": "📖",
        },
        {
            "topic": "As palavras que mais aparecem na documentação de IA: model, prompt, token, batch",
            "module": 2,
            "icon": "🔤",
        },
    ],
    2: [
        {
            "topic": "Como ler uma mensagem de erro em inglês: da última linha à causa",
            "module": 1,
            "icon": "🧯",
        },
        {
            "topic": "Os erros que você vai ver toda semana: KeyError, ValueError e Timeout",
            "module": 2,
            "icon": "🚨",
        },
    ],
    3: [
        {
            "topic": "Escrever um prompt em inglês: contexto, tarefa e formato",
            "module": 1,
            "icon": "✍️",
        },
        {
            "topic": "Escrever um relato de bug em inglês: sintoma, passos e esperado",
            "module": 2,
            "icon": "🐞",
        },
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
            1: "Estágio 1: Python que a IA exige",
            2: "Bloco 1: Fundamentos da Engenharia de IA",
        },
        "stages": AI_ENGINEERING_TOPICS,
    },
    TECHNICAL_ENGLISH: {
        "id": TECHNICAL_ENGLISH,
        "title": "Inglês técnico",
        "subtitle": "Ler doc, ler erro e escrever — com a tradução ao lado",
        "pedagogy": "technical_english",
        "stage_label": "Módulo",
        "stage_titles": {
            1: "Módulo 1: ler documentação",
            2: "Módulo 2: ler mensagens de erro",
            3: "Módulo 3: escrever em inglês técnico",
        },
        "stages": TECHNICAL_ENGLISH_TOPICS,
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
