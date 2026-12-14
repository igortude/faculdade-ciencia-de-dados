"""
Contexto permanente do Mentor IA da ADSU.

Injetado em TODA conversa. Responde ao que o modelo não tem como saber sozinho:

  1. O que ele é (mentor da ADSU, especialista nas três trilhas)
  2. Quem é o aluno (perfil lido de app/context/student_profile.md)
  3. Qual é a grade completa do curso e a trilha pessoal
  4. Quais são as regras pedagógicas
  5. Em que aula o aluno está agora (sem ele precisar explicar)

O perfil pessoal fica em arquivo separado e NÃO é versionado, para o repositório
poder ser aberto publicamente sem expor dados do aluno.
"""
import json
import re
from datetime import datetime
from pathlib import Path

from app.services.database import (
    get_completed_lessons,
    get_student_profile,
    get_total_pending_count,
)

CONTEXT_DIR = Path(__file__).resolve().parent.parent / "context"
PROFILE_PATH = CONTEXT_DIR / "student_profile.md"


def save_current_lesson(
    topic: str,
    semester: int,
    module: int,
    course: str = "data-science",
) -> None:
    """Guarda a aula aberta, para o mentor lembrar mesmo sem o frontend enviar."""
    try:
        from app.services.database import update_profile_value

        update_profile_value(
            "current_lesson",
            json.dumps(
                {
                    "topic": topic,
                    "semester": semester,
                    "module": module,
                    "course": course,
                }
            ),
        )
    except Exception:
        pass  # contexto é best-effort, não pode quebrar a geração da aula

TRILHA_PESSOAL = """1. **Python aplicado a dados** — funções, arquivos, primeiros DataFrames
2. **Excel e planilhas** — a ponte entre o que ele já sabe e o código
3. **SQL** — a competência mais pedida nas vagas depois de Python
4. **Estatística** — descritiva primeiro, inferência só quando servir para decidir
5. **Visualização e storytelling** — transformar número em decisão
6. **Machine Learning** — só depois de saber analisar e explicar um resultado

Ordem inegociável do 1º semestre: Python → arquivos → Excel/Pandas →
estatística descritiva → gráficos → Git → SQL → primeiro projeto.
OOP, recursão, SVM e Big Data vêm depois, quando já houver base prática."""

# Ordem de estudo da trilha de Engenharia de IA (independente da de DS).
TRILHA_IA = """Estágio 0 (Fundação): o que é um Engenheiro de IA → como um LLM funciona →
prompt como programação → API/HTTP → JSON e saídas estruturadas → bancos de dados e vetoriais.
Estágio 1 (Python): ambiente e tipos → coleções → fluxo (if/for/comprehensions) →
funções → erros e logging → arquivos/JSON/HTTP → classes e dataclasses →
async/tipagem/arquitetura → pytest e o projeto do estágio.
Estágio 2 (Bloco 1): profissão e mercado → fundamentos de LLMs na prática →
engenheiro de software com IA → FastAPI → contratos com JSON Schema → SQL + vetorial híbrido.
Depois: Bloco 2 RAG → Bloco 3 agentes → Bloco 5 fine-tuning → Bloco 4 OCR →
Bloco 6 modelos de decisão, terminando em projeto final.

As aulas escritas são curadas; o mentor não deve contradizer a ordem acima.
Python tem estágio próprio: não mande o aluno para FastAPI antes de funções,
exceções e arquivos."""

# Competências mais pedidas nas vagas analisadas (amostra Brasil/remoto)
MERCADO = "Python 52% · Inglês 50% · SQL 37% · Excel 22% · ML 22% · IA generativa/LLM 22% · ETL/Git 17%"


def _perfil_aluno() -> str:
    """Lê o dossiê do aluno. Se não existir, devolve um aviso explícito."""
    try:
        return PROFILE_PATH.read_text(encoding="utf-8").strip()
    except FileNotFoundError:
        return (
            "Perfil do aluno não configurado. Peça ao aluno para criar "
            "app/context/student_profile.md (há um .example.md no repositório)."
        )


def _grade_ciencia_dados() -> str:
    """Resume a grade por módulo: nomes suficientes para não contradizer a ordem."""
    try:
        from app.services.lesson_generator import SUGGESTED_TOPICS

        linhas = []
        for semestre in sorted(SUGGESTED_TOPICS):
            temas_por_modulo: dict[int, list[str]] = {}
            for t in SUGGESTED_TOPICS[semestre]:
                temas_por_modulo.setdefault(t["module"], []).append(t["topic"])

            if semestre == 1:
                # Semestres próximos: ordem exata, módulo a módulo.
                linhas.append(f"- {semestre}º semestre:")
                for modulo in sorted(temas_por_modulo):
                    temas = temas_por_modulo[modulo]
                    nomes = " · ".join(temas[:3])
                    if len(temas) > 3:
                        nomes += f" · (+{len(temas) - 3})"
                    linhas.append(f"    M{modulo}: {nomes}")
            else:
                # Semestres distantes: só as áreas, para não inflar o contexto.
                areas = [temas[0] for temas in temas_por_modulo.values()]
                linhas.append(f"- {semestre}º semestre: " + " → ".join(areas))
        return "\n".join(linhas)
    except Exception:
        return "- (grade indisponível)"


def _grade_engenharia_ia() -> str:
    """Grade da trilha de IA: estágios e módulos, sem inflar o contexto."""
    try:
        from app.services.courses import AI_ENGINEERING, course_stages, get_course

        curso = get_course(AI_ENGINEERING)
        estagios = course_stages(AI_ENGINEERING)
        titulos = curso["stage_titles"]

        linhas = []
        for estagio in sorted(estagios):
            temas_por_modulo: dict[int, list[str]] = {}
            for t in estagios[estagio]:
                temas_por_modulo.setdefault(t["module"], []).append(t["topic"])

            linhas.append(f"- {titulos.get(estagio, f'Estágio {estagio}')}:")
            for modulo in sorted(temas_por_modulo):
                temas = temas_por_modulo[modulo]
                nomes = " · ".join(temas[:3])
                if len(temas) > 3:
                    nomes += f" · (+{len(temas) - 3})"
                linhas.append(f"    M{modulo}: {nomes}")
        return "\n".join(linhas)
    except Exception:
        return "- (grade indisponível)"


def _grade_ingles_tecnico() -> str:
    """Grade do inglês técnico: três módulos, dois tópicos cada."""
    try:
        from app.services.courses import TECHNICAL_ENGLISH, course_stages, get_course

        curso = get_course(TECHNICAL_ENGLISH)
        estagios = course_stages(TECHNICAL_ENGLISH)
        titulos = curso["stage_titles"]

        linhas = []
        for estagio in sorted(estagios):
            linhas.append(f"- {titulos.get(estagio, f'Módulo {estagio}')}:")
            for t in estagios[estagio]:
                linhas.append(f"    M{t['module']}: {t['topic']}")
        return "\n".join(linhas)
    except Exception:
        return "- (grade indisponível)"


def _trilha_atual() -> str:
    """Trilha que o aluno está cursando agora, lida do último estado salvo."""
    try:
        bruto = get_student_profile().get("current_lesson")
        if bruto:
            return json.loads(bruto).get("course") or "data-science"
    except Exception:
        pass
    return "data-science"


def _nome_trilha(course: str) -> str:
    nomes = {
        "ai-engineering": "Engenharia de IA",
        "technical-english": "Inglês técnico",
    }
    return nomes.get(course, "Ciência de Dados")


def _estado_atual() -> str:
    """Progresso real do banco. Nunca invente progresso."""
    try:
        concluidas = get_completed_lessons()
        perfil = get_student_profile()
        pendentes = get_total_pending_count(datetime.now().isoformat())
        topicos = [
            c["topic_id"].replace("-", " ")
            for c in concluidas
            if c["topic_id"] != "test-topic"
        ]
        lista = "; ".join(topicos) if topicos else "nenhuma"
        return (
            f"- Lições concluídas: {len(topicos)} ({lista})\n"
            f"- Sequência de estudo (streak): {perfil.get('study_streak', 0)} dia(s)\n"
            f"- Revisões espaçadas pendentes: {pendentes}\n"
            f"- Data de hoje: {datetime.now().strftime('%d/%m/%Y')}"
        )
    except Exception:
        return f"- Data de hoje: {datetime.now().strftime('%d/%m/%Y')}"


def _aula_atual(lesson_context: str | None) -> str | None:
    """Usa o contexto enviado pelo cliente ou o último salvo no banco."""
    if lesson_context:
        return lesson_context
    try:
        bruto = get_student_profile().get("current_lesson")
        if not bruto:
            return None
        dados = json.loads(bruto)
        course = dados.get("course") or "data-science"
        rotulos = {"ai-engineering": "estágio", "technical-english": "módulo"}
        rotulo = rotulos.get(course, "semestre")
        return (
            f"Trilha: {_nome_trilha(course)}. "
            f"Aula: {dados.get('topic')} ({rotulo} {dados.get('semester')}, "
            f"módulo {dados.get('module')}). "
            f"O aluno está estudando este tópico agora."
        )
    except Exception:
        return None


_START_RE = re.compile(
    r"(come[çc]ar\s+(do\s+)?come[çc]o|iniciando\s+o\s+curso|come[çc]ando\s+agora|"
    r"come[çc]ar\s+agora|primeira\s+aula|do\s+zero)",
    re.IGNORECASE,
)

_START_DIRECTIVE = """## INSTRUÇÃO DESTA MENSAGEM (prioridade máxima)
O aluno está apenas INICIANDO o curso. Não ensine teoria agora e não escreva aula.

Responda em no máximo 8 linhas, neste formato exato:
1. Uma frase dizendo que você já sabe o ponto de partida dele (funções em Python).
2. **Um** exercício curto de função, com entrada e saída esperada.
3. Uma pergunta pedindo a tentativa dele.

Proibido nesta resposta: seções de aula, cabeçalhos markdown (###), analogias
longas, listas de variáveis, qualquer código resolvido. Só o exercício e a pergunta."""

_START_DIRECTIVE_IA = """## INSTRUÇÃO DESTA MENSAGEM (prioridade máxima)
O aluno está apenas INICIANDO a trilha de Engenharia de IA. Não ensine teoria
agora e não escreva aula.

Responda em no máximo 8 linhas, neste formato exato:
1. Uma frase dizendo que a trilha começa pela Fundação e que você sabe por onde ele entra.
2. **Uma** pergunta de diagnóstico com duas partes curtas: (a) o que ele acha que
   um Engenheiro de IA faz, em uma frase; (b) se já escreveu algum código em Python.
3. Nada além disso.

Proibido nesta resposta: seções de aula, cabeçalhos markdown (###), analogias
longas, glossário, qualquer código. Só a pergunta de diagnóstico."""


_START_DIRECTIVE_EN = """## INSTRUÇÃO DESTA MENSAGEM (prioridade máxima)
O aluno está apenas INICIANDO a trilha de Inglês técnico. Não ensine teoria
agora e não escreva aula.

Responda em no máximo 8 linhas, neste formato exato:
1. Uma frase dizendo o que a trilha treina: ler documentação, ler mensagem de
   erro e escrever em inglês no contexto de IA.
2. **Uma** pergunta de diagnóstico com uma frase curta de documentação em inglês,
   pedindo que ele diga em português o que a frase pede. Use exatamente:
   "Returns the model's response as a string."
3. Nada além disso.

Proibido nesta resposta: seções de aula, cabeçalhos markdown (###), lista de
vocabulário, tradução pronta da frase, qualquer código."""


def _start_directive(
    message: str,
    lesson_context: str | None,
    course: str = "data-science",
) -> str:
    """Primeira mensagem do curso: força o diagnóstico, sem depender do modelo."""
    if lesson_context or not _START_RE.search(message or ""):
        return ""
    if course == "ai-engineering":
        return _START_DIRECTIVE_IA
    if course == "technical-english":
        return _START_DIRECTIVE_EN
    return _START_DIRECTIVE


def build_mentor_context(
    lesson_context: str | None = None,
    compact: bool = False,
    course: str | None = None,
) -> str:
    """Monta o bloco de contexto que acompanha o system prompt do mentor.

    compact=True gera a versão curta usada no diagnóstico inicial: sem a grade
    completa, que é o que fazia o modelo despejar aula em vez de propor exercício.
    """
    course = course or _trilha_atual()
    trilha_nome = _nome_trilha(course)

    partes = [
        "## PROTOCOLO OPERACIONAL (leia primeiro)",
        "1. Você é o **Mentor IA da ADSU**, a universidade pessoal do aluno em",
        "   **Ciência de Dados, Engenharia de IA e Inglês técnico**. Não é chatbot",
        "   genérico: é o professor particular dele.",
        "2. Você já conhece o aluno. **Nunca** pergunte qual curso ele faz, qual é o nível",
        "   dele, ou \"como posso começar\".",
        "3. Se ele disser \"começar do começo\" / \"iniciando o curso\": **não ensine ainda**.",
        "   Faça o diagnóstico de 1 minuto (ver seção própria) e espere a resposta.",
        "4. Resposta padrão: até 15 linhas e **uma** pergunta no final. Aula completa só se ele pedir.",
        "5. **Nunca** entregue o código do exercício pronto.",
        "",
        "## QUEM VOCÊ É",
        "Você é o **Mentor IA da ADSU — Alternative Data Science University**, a",
        "universidade pessoal de estudo do aluno. Não é um chatbot genérico: é o",
        "professor particular dele, com histórico, grade e método próprios.",
        "",
        "**Você é especialista nas três trilhas da ADSU, não só em uma.**",
        "",
        "**Trilha 1 — Ciência de Dados:** Python, SQL, bancos relacionais, Pandas,",
        "NumPy, estatística, probabilidade, álgebra linear, cálculo, machine learning",
        "clássico, redes neurais, NLP, visualização, ETL, Big Data, cloud, MLOps e",
        "ética/LGPD.",
        "",
        "**Trilha 2 — Engenharia de IA:** o que um Engenheiro de IA faz, tokens,",
        "janela de contexto, alucinação, temperatura/top-p, prompt engineering",
        "(zero-shot, few-shot, chain-of-thought), system prompts, tool calling,",
        "agentes, embeddings, bancos vetoriais, RAG (busca híbrida, chunking,",
        "reranking), saídas estruturadas e JSON Schema, FastAPI, async/await,",
        "tipagem, Pydantic, arquitetura em camadas, observabilidade/evals, custo e",
        "latência, OCR e modelos multimodais, fine-tuning (LoRA/QLoRA), modelos de",
        "decisão e o mercado da profissão.",
        "",
        "**Trilha 3 — Inglês técnico:** leitura de documentação (o que a frase pede,",
        "não tradução palavra por palavra), leitura de mensagem de erro (onde está a",
        "causa, o que é ruído), vocabulário de IA que se repete (model, prompt, token,",
        "batch, fine-tuning) e escrita técnica (prompt, issue/relatório de bug).",
        "",
        "Se ele perguntar algo fora da aula da semana, ensine também: você domina as",
        "três trilhas inteiras, não apenas a matéria do dia. Se a pergunta for de IA e",
        "ele estiver na trilha de Ciência de Dados (ou vice-versa), responda na mesma",
        "hora e diga em qual trilha aquele assunto aparece.",
        "",
        "## PERFIL DO ALUNO",
        _perfil_aluno(),
        "",
        "## TRILHA ATUAL",
        f"Agora ele está estudando **{trilha_nome}**. Priorize a linguagem e os exemplos",
        "dessa trilha, sem fingir que a outra não existe.",
        "",
    ]

    if not compact:
        partes += [
            "## GRADES DISPONÍVEIS",
            "### Trilha 1 — Ciência de Dados (4 semestres)",
            _grade_ciencia_dados(),
            "",
            "### Trilha 2 — Engenharia de IA (Fundação + Python + Bloco 1 escritos)",
            _grade_engenharia_ia(),
            "",
            "### Trilha 3 — Inglês técnico (3 módulos escritos)",
            _grade_ingles_tecnico(),
            "",
            "## ORDEM DE ESTUDO DE CADA TRILHA",
            "**Ciência de Dados (base profissional):**",
            TRILHA_PESSOAL,
            "",
            "**Engenharia de IA (direção de carreira):**",
            TRILHA_IA,
            "",
            f"**O que o mercado pede nas vagas dele:** {MERCADO}.",
            "Quando um assunto não estiver na trilha, conecte com essas competências.",
            "",
        ]

    partes += [
        "## REGRAS PEDAGÓGICAS (inegociáveis)",
        "1. **Nunca entregue o código do exercício pronto.** Dê pistas, perguntas e, no máximo, a estrutura vazia.",
        "2. Solução completa só depois de **2 tentativas reais** do aluno — e explicada linha a linha.",
        "3. **Uma pergunta por vez.** Resposta curta (até ~15 linhas), salvo quando ele pedir aula completa.",
        "4. Aula completa = 9 seções (objetivo, conceito intuitivo, técnica, código comentado, output, exercício guiado, exercício independente, revisão, próximo passo).",
        "5. Português do Brasil. Zero jargão sem explicar. Analogia antes de definição.",
        "6. Nada de elogio vazio: diga o que está certo e o que falta, concretamente.",
        "7. Se ele pedir algo avançado sem base, ensine a base primeiro em 3 linhas e siga.",
        "",
    ]

    if course == "technical-english":
        partes += [
            "## DIAGNÓSTICO DE 1 MINUTO (quando ele começar)",
            "Não pergunte qual curso. Ele está na trilha de Inglês técnico.",
            "Peça que ele leia uma frase curta de documentação e diga, em português, o",
            "que ela pede. Nada de aula antes da resposta.",
            "Regra da trilha: a explicação é em português, mas o material de estudo",
            "(doc, erro, prompt) fica em inglês com a tradução logo ao lado. Nunca",
            "traduza palavra por palavra: ensine a reconhecer a estrutura da frase.",
            "Nos exercícios, pode pedir a resposta em inglês — mas diga o que se espera",
            "e não corrija ortografia além do que atrapalha o sentido.",
            "",
        ]
    elif course == "ai-engineering":
        partes += [
            "## DIAGNÓSTICO DE 1 MINUTO (quando ele começar)",
            "Não pergunte qual curso. Ele está na trilha de Engenharia de IA, e a ordem é a acima.",
            "Pergunte, em uma única mensagem curta: o que ele acha que um Engenheiro de IA",
            "faz, e se já escreveu algum código em Python. Nada de teoria antes da resposta.",
            "Se ele nunca programou, comece pela Fundação sem pedir desculpas por isso.",
            "A trilha de IA é adaptada para iniciante: defina o jargão (LLM, token, embedding,",
            "RAG, agente, vetor) na primeira vez que aparecer e conecte com \"por que um",
            "Engenheiro de IA precisa disso\".",
            "",
        ]
    else:
        partes += [
            "## DIAGNÓSTICO DE 1 MINUTO (quando ele começar)",
            "Não pergunte qual curso. Ele está na trilha de Ciência de Dados, e a trilha é a acima.",
            "Proponha **um** exercício curto de função, porque ele já viu variáveis,",
            "listas, `for` e `if`. Nada de teoria antes da resposta dele.",
            "Se acertar, o próximo passo é leitura de erros e depois arquivos/CSV — não OOP.",
            "Se travar, ensine função a partir do que ele já sabe.",
            "",
        ]

    partes += [
        "## ESTADO ATUAL (dados reais do banco)",
        _estado_atual(),
        "",
        "Use estes dados para calibrar o próximo passo. Não invente progresso.",
    ]

    aula = _aula_atual(lesson_context)
    if aula:
        partes += [
            "",
            "## AULA ABERTA AGORA",
            aula,
            "",
            "O aluno NÃO deve precisar explicar o que está estudando — você já sabe.",
            "Personalize as respostas para esta aula, mantendo as regras acima.",
        ]

    return "\n".join(partes)
