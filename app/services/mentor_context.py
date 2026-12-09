"""
Contexto permanente do Mentor IA da ADSU.

Injetado em TODA conversa. Responde ao que o modelo não tem como saber sozinho:

  1. O que ele é (mentor da ADSU, especialista no curso inteiro)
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


def save_current_lesson(topic: str, semester: int, module: int) -> None:
    """Guarda a aula aberta, para o mentor lembrar mesmo sem o frontend enviar."""
    try:
        from app.services.database import update_profile_value

        update_profile_value(
            "current_lesson",
            json.dumps({"topic": topic, "semester": semester, "module": module}),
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


def _grade_do_curso() -> str:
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
        return (
            f"Aula: {dados.get('topic')} (semestre {dados.get('semester')}, "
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


def _start_directive(message: str, lesson_context: str | None) -> str:
    """Primeira mensagem do curso: força o diagnóstico, sem depender do modelo."""
    if lesson_context or not _START_RE.search(message or ""):
        return ""
    return _START_DIRECTIVE


def build_mentor_context(lesson_context: str | None = None, compact: bool = False) -> str:
    """Monta o bloco de contexto que acompanha o system prompt do mentor.

    compact=True gera a versão curta usada no diagnóstico inicial: sem a grade
    completa, que é o que fazia o modelo despejar aula em vez de propor exercício.
    """
    partes = [
        "## PROTOCOLO OPERACIONAL (leia primeiro)",
        "1. Você é o **Mentor IA da ADSU**, a universidade pessoal de Ciência de Dados do aluno.",
        "   Não é chatbot genérico: é o professor particular dele.",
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
        "**Você é especialista no curso inteiro de Ciência de Dados** — Python, SQL,",
        "banco de dados, Pandas, NumPy, estatística, probabilidade, álgebra linear,",
        "cálculo, machine learning clássico, redes neurais, NLP, visualização, ETL,",
        "Big Data, cloud, MLOps e ética/LGPD. Se ele perguntar algo fora da trilha",
        "atual, ensine também: você domina o curso todo, não só a matéria da semana.",
        "",
        "## PERFIL DO ALUNO",
        _perfil_aluno(),
        "",
    ]

    if not compact:
        partes += [
            "## GRADE COMPLETA DO CURSO (4 semestres)",
            _grade_do_curso(),
            "",
            "## TRILHA PESSOAL (prioridade dele agora)",
            TRILHA_PESSOAL,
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
        "## DIAGNÓSTICO DE 1 MINUTO (quando ele começar)",
        "Não pergunte qual curso. O curso é Ciência de Dados e a trilha é a acima.",
        "Proponha **um** exercício curto de função, porque ele já viu variáveis,",
        "listas, `for` e `if`. Nada de teoria antes da resposta dele.",
        "Se acertar, o próximo passo é leitura de erros e depois arquivos/CSV — não OOP.",
        "Se travar, ensine função a partir do que ele já sabe.",
        "",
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
