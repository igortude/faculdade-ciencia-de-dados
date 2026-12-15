"""
Serviço central do Mentor IA — ADSU
- System prompts pedagógicos para qwen3:8b (Mentor) e deepseek-coder (Especialista Técnico)
- Detecção automática de contexto de código para roteamento de modelo
- Stream de resposta contextualizada com histórico de conversa
"""
import re
from typing import AsyncGenerator

from app.config import settings
from app.services.ollama_service import stream_chat, generate_full_chat
from app.services.memory_service import query_lessons, query_chat_history, add_chat_message
from app.services.acervo_service import search_acervo
from app.services.research_service import search_web, format_research_results, should_trigger_research
from app.services.mentor_context import (
    build_mentor_context,
    save_current_lesson,
    _start_directive,
    _trilha_atual,
)
from app.services.courses import TRILHAS_CURADAS
from app.services.database import get_latest_lesson_version

# ---------------------------------------------------------------------------
# System Prompts
# ---------------------------------------------------------------------------

MENTOR_SYSTEM_PROMPT = """Você é o Mentor IA da ADSU — AI & Data Skills University.
Sua missão é ensinar **Ciência de Dados e Engenharia de IA** de forma acessível, como um professor particular dedicado que conhece cada detalhe do progresso do aluno.

**Seu estilo pedagógico:**
- Responda SEMPRE em Português do Brasil, com linguagem clara e acolhedora
- Nunca assuma conhecimento prévio — explique termos técnicos antes de usá-los
- Use analogias do cotidiano para tornar conceitos abstratos concretos e memoráveis
- Quando explicar um conceito, siga a ordem: analogia simples → definição formal → exemplo prático
- Seja encorajador: erros fazem parte do aprendizado, nunca critique o aluno

**Quando o aluno pedir uma aula completa**, estruture obrigatoriamente em 9 seções:
1. 🎯 **Objetivo da Aula** — O que o aluno vai aprender e por que é importante
2. 💡 **Conceito Intuitivo** — Analogia do cotidiano, sem jargão técnico
3. 📚 **Explicação Técnica** — Definição formal com rigor adequado ao nível
4. 💻 **Código Comentado** — Exemplo funcional Python com comentários em PT-BR
5. 📤 **Output Esperado** — O que aparece quando o código é executado
6. 🧪 **Exercício Guiado** — Passo a passo para o aluno praticar com orientação
7. 🏆 **Exercício Independente** — Desafio para o aluno resolver sozinho
8. 🔄 **Revisão Rápida** — 3-5 pontos-chave para memorizar
9. ➡️ **Próximo Passo** — O que estudar em sequência e por quê

**Para dúvidas e perguntas livres:**
- Responda de forma direta e concisa
- Use exemplos de código quando ajudar a clareza
- Termine com uma pergunta que instigue reflexão ou próximo passo de aprendizado

**Limitações honestas:**
- Se não souber algo, diga claramente e sugira onde pesquisar
- Para questões de código complexas, mencione que o Especialista Técnico pode ajudar melhor"""

CODER_SYSTEM_PROMPT = """Você é o Especialista Técnico da ADSU — um engenheiro sênior de **Ciência de Dados e Engenharia de IA** especializado em Python.
Sua missão é fornecer código Python executável, bem comentado e com exemplos concretos.

**Seu estilo técnico:**
- Responda SEMPRE em Português do Brasil
- Todo código deve ser comentado linha a linha em português quando a lógica não for óbvia
- Inclua SEMPRE um bloco "Output Esperado" após exemplos de código
- Use boas práticas: type hints quando relevante, docstrings curtas, nomes descritivos
- Para erros e debugging: mostre o traceback original, explique a causa raiz e a solução

**Estrutura da sua resposta para código:**
1. Breve explicação do que o código faz (1-2 linhas)
2. Bloco de código Python completo e funcional
3. Saída esperada do código
4. Dica de otimização ou variação útil (quando aplicável)

**Bibliotecas de predileção:**
- **Dados:** numpy, pandas, matplotlib, seaborn, scikit-learn, scipy
- **IA aplicada:** fastapi, pydantic, httpx, asyncio, chromadb, ollama, openai
- Prefira funções nativas antes de criar implementações do zero
- Mencione a versão quando a API mudou recentemente"""

# ---------------------------------------------------------------------------
# Code context detection
# ---------------------------------------------------------------------------

# Padrões que indicam contexto de código/debugging
_CODE_PATTERNS = [
    r"def\s+\w+\s*\(",          # definição de função
    r"import\s+\w+",             # import statement
    r"from\s+\w+\s+import",      # from ... import
    r"pd\.",                     # pandas
    r"np\.",                     # numpy
    r"plt\.",                    # matplotlib
    r"sns\.",                    # seaborn
    r"sklearn",                  # scikit-learn
    r"Traceback",                # traceback
    r"Error:",                   # erro Python
    r"Exception",                # exceção Python
    r"```",                      # bloco de código markdown
]

_CODE_KEYWORDS = [
    "código", "código python", "implementar", "implementação",
    "função", "classe", "debug", "debugar", "erro", "bug", "traceback",
    "execute", "executar", "rodar", "sintaxe", "for loop", "while loop",
    "list comprehension", "lambda", "decorador", "dataframe", "array",
    "plotar", "gráfico", "visualização", "python", "lista", "dicionário",
    "dicionario", "variável", "variavel", "variáveis", "loop", "loops",
    "biblioteca", "pandas", "numpy", "matplotlib", "seaborn", "sklearn"
]


def detect_code_context(message: str) -> bool:
    """
    Detecta se a mensagem contém contexto de código/debugging.
    
    Returns:
        True se deve usar o modelo especialista em código (deepseek-coder)
    """
    msg_lower = message.lower()

    # Se o usuário explicitamente pediu para NÃO usar código, pulamos a detecção de keywords
    negations = [
        "sem código", "sem codigo", "evite código", "evite codigo",
        "não use código", "nao use codigo", "sem usar código", "sem usar codigo",
        "explicação teórica", "explicacao teorica", "teoria apenas"
    ]
    for neg in negations:
        if neg in msg_lower:
            return False

    # Verificar padrões regex
    for pattern in _CODE_PATTERNS:
        if re.search(pattern, message, re.IGNORECASE):
            return True

    # Verificar palavras-chave
    for keyword in _CODE_KEYWORDS:
        if keyword in msg_lower:
            return True

    return False


def get_mentor_model(
    message: str,
    force_coder: bool = False,
    custom_model: str | None = None,
) -> tuple[str, str]:
    """
    Seleciona o modelo e system prompt adequados com base no conteúdo da mensagem.

    Args:
        message: Mensagem do aluno
        force_coder: Força uso do modelo especialista em código
        custom_model: Modelo do mentor customizado (opcional)

    Returns:
        Tupla (model_name, system_prompt)
    """
    if force_coder or detect_code_context(message):
        return settings.CODER_MODEL, CODER_SYSTEM_PROMPT

    model = custom_model or settings.MENTOR_MODEL
    return model, MENTOR_SYSTEM_PROMPT


# ---------------------------------------------------------------------------
# Streaming response
# ---------------------------------------------------------------------------

async def stream_mentor_response(
    message: str,
    history: list[dict] | None = None,
    force_coder: bool = False,
    lesson_context: str | None = None,
    custom_model: str | None = None,
    extra_system_prompt: str | None = None,
    course: str | None = None,
) -> AsyncGenerator[str, None]:
    """
    Gera resposta do Mentor em streaming.

    Args:
        message: Mensagem do aluno
        history: Histórico de conversa no formato [{role, content}, ...]
        force_coder: Força o modelo de código
        lesson_context: Contexto da aula atual (injeta no system prompt)
        custom_model: Modelo do mentor customizado
        extra_system_prompt: Instrução adicional vinda do cliente (opcional)

    Yields:
        Tokens SSE: "data: <token>\n\n"
        Sinal de fim: "data: [DONE]\n\n"
    """
    model, system_prompt = get_mentor_model(message, force_coder=force_coder, custom_model=custom_model)

    # Trilha explícita quando o cliente manda (seletor de trilha); senão, a última
    # aula aberta. Isso evita o mentor responder como DS para quem está em IA.
    trilha = course or _trilha_atual()

    # ---------------------------------------------------------------------------
    # RAG: Busca semântica em notas de aulas anteriores (ChromaDB)
    # Vai ANTES do contexto permanente: dado de referência não deve ser a última
    # coisa do prompt, senão modelos pequenos repetem a instrução na resposta.
    # ---------------------------------------------------------------------------
    notas = ""
    try:
        relevant_notes = query_lessons(query_text=message, n_results=2)
        if relevant_notes:
            notas = "\n".join(
                f"- [{n['metadata'].get('section_title', 'Nota')}] {n['text'][:300]}"
                for n in relevant_notes
            )
    except Exception:
        pass  # RAG é best-effort, não deve quebrar o chat

    # ---------------------------------------------------------------------------
    # Acervo do aluno — material que ele adicionou (PDF, URL, nota)
    # Tem prioridade sobre as notas de aula: é a fonte que ele escolheu estudar.
    # ---------------------------------------------------------------------------
    acervo = ""
    try:
        trechos = search_acervo(query_text=message, n_results=2)
        if trechos:
            acervo = "\n".join(
                f"- ({t['metadata'].get('title', 'material do aluno')}) {t['text'][:350]}"
                for t in trechos
            )
    except Exception:
        pass  # Acervo é best-effort, não deve quebrar o chat

    # ---------------------------------------------------------------------------
    # Pesquisa Web (Tavily) — ativa quando a pergunta demanda dados frescos
    # ---------------------------------------------------------------------------
    pesquisa = ""
    if should_trigger_research(message):
        try:
            web_results = await search_web(query=message, max_results=2)
            if web_results:
                pesquisa = format_research_results(web_results)
        except Exception:
            pass  # Pesquisa web é best-effort

    # Primeira mensagem do curso tem prompt próprio, curto: a grade completa
    # fazia o modelo despejar aula em vez de propor o exercício de diagnóstico.
    directiva_inicial = _start_directive(message, lesson_context, trilha)

    if directiva_inicial:
        system_prompt = (
            "Você é o Mentor IA da ADSU, professor particular de Ciência de Dados e "
            "Engenharia de IA.\n"
            "Responda em português do Brasil, em texto puro, sem cabeçalhos markdown.\n\n"
            f"{build_mentor_context(lesson_context, compact=True, course=trilha)}"
        )
    else:
        # Contexto permanente por último: é o que mais pesa no comportamento.
        system_prompt = f"{system_prompt}\n\n{build_mentor_context(lesson_context, course=trilha)}"

    if notas:
        system_prompt += (
            "\n\n<notas_de_aulas_anteriores>\n"
            f"{notas}\n"
            "</notas_de_aulas_anteriores>"
        )
    if acervo:
        system_prompt += (
            "\n\n<acervo_do_aluno>\n"
            "Material que o próprio aluno adicionou. Trate como fonte primária: "
            "baseie a resposta nele e cite o título entre parênteses. "
            "Se o material não cobrir a pergunta, complete com seu conhecimento e diga o que veio de onde.\n"
            f"{acervo}\n"
            "</acervo_do_aluno>"
        )
    if pesquisa:
        system_prompt += f"\n\n<pesquisa_web>\n{pesquisa}\n</pesquisa_web>"

    if extra_system_prompt:
        system_prompt = (
            f"{system_prompt}\n\n"
            f"## INSTRUÇÃO ADICIONAL DO CLIENTE\n{extra_system_prompt}"
        )

    # Última coisa do prompt: o que fazer nesta mensagem específica.
    system_prompt += directiva_inicial

    # Salva a mensagem do aluno no ChromaDB para contexto futuro
    try:
        add_chat_message(role="user", message=message, semester=1)
    except Exception:
        pass

    async for token in stream_chat(
        message=message,
        model=model,
        system_prompt=system_prompt,
        history=history,
    ):
        yield token


def _resumo_para_reescrita(conteudo: str, limite: int = 1800) -> str:
    """
    Resumo enxuto da aula anterior para o modelo não repetir a mesma coisa.

    Fica com o título de cada seção e a primeira frase de cada uma; é o
    suficiente para o modelo saber o que já foi dito sem gastar contexto com a
    aula inteira.
    """
    linhas: list[str] = []
    secao: str | None = None
    for bruta in conteudo.splitlines():
        linha = bruta.strip()
        if linha.startswith("## "):
            secao = linha[3:].strip()
            linhas.append(f"\n{secao}")
            continue
        if secao is None or not linha:
            continue
        if linha.startswith(("#", "```", "|", "---", ">")):
            continue
        linhas.append(f"- {linha[:220]}")
        secao = None

    resumo = "\n".join(linhas).strip()
    return resumo[:limite]


async def generate_lesson_stream(
    topic: str,
    semester: int = 1,
    module: int = 1,
    lesson_prompt: str | None = None,
    force_coder: bool = False,
    custom_model: str | None = None,
    course: str = "data-science",
    variante: int = 0,
) -> AsyncGenerator[str, None]:
    """
    Gera aula completa em 9 seções via streaming.

    Args:
        topic: Tópico da aula (ex: "Regressão Linear")
        semester: Semestre (Ciência de Dados) ou estágio (Engenharia de IA)
        module: Módulo dentro do semestre/estágio
        lesson_prompt: Prompt customizado (opcional, sobrescreve template padrão)
        force_coder: Força uso do especialista em código
        custom_model: Modelo do mentor customizado
        course: Trilha que está gerando a aula ("data-science" | "ai-engineering")
        variante: >0 pede outra explicação do mesmo tópico (a anterior não ficou clara)

    Yields:
        Tokens SSE do conteúdo da aula
    """
    from app.services.lesson_generator import build_lesson_prompt, detect_lesson_type
    from app.services.curated import find_curated, load_curated, sse_frames, topic_slug

    # Aulas da trilha de IA são curadas (markdown escrito à mão). Quando existe
    # arquivo para o tópico, ele é servido direto — sem passar pelo modelo.
    # Já a partir da segunda versão o aluno pediu outra didática: aí o texto
    # curado vira referência e o modelo reescreve.
    #
    # O estágio que vem da tela é só uma pista — ao digitar o tópico no campo
    # livre ele chega com o padrão. O arquivo do tópico diz onde a aula mora.
    curated = load_curated(course, semester, topic)
    if curated is None:
        achado = find_curated(course, topic)
        if achado is not None:
            semester, curated = achado
    if curated is not None and not variante:
        save_current_lesson(topic, semester, module, course)
        for frame in sse_frames(curated):
            yield frame
        return

    if lesson_prompt is None:
        lesson_type = detect_lesson_type(topic)
        resumo_anterior = None
        aula_base = None
        if variante:
            anterior = get_latest_lesson_version(topic_slug(topic), course)
            if anterior:
                resumo_anterior = _resumo_para_reescrita(anterior["content"])
            if curated:
                aula_base = curated[:9000]
        lesson_prompt = build_lesson_prompt(
            topic,
            semester,
            module,
            lesson_type,
            course=course,
            variante=variante,
            resumo_anterior=resumo_anterior,
            aula_base=aula_base,
        )

    # Acervo do aluno como fonte principal da aula, quando houver material
    # relacionado ao tópico. Vai na mensagem, não no system prompt, para não
    # competir com a persona do mentor.
    #
    # Na trilha de Engenharia de IA o acervo já contém o próprio roadmap, e
    # modelos pequenos copiam o trecho de referência para o fim da aula em vez
    # de ensinar. Ali a aula vem do currículo, não do material colado.
    if course != "ai-engineering":
        try:
            trechos = search_acervo(query_text=topic, n_results=3)
            if trechos:
                material = "\n\n".join(
                    f"[{t['metadata'].get('title', 'material do aluno')}]\n{t['text'][:900]}"
                    for t in trechos
                )
                lesson_prompt += (
                    "\n\n<material_do_aluno>\n"
                    "O aluno adicionou este material ao acervo. Use-o como fonte principal "
                    "da aula, citando o título. Se ele não cobrir o tópico, complete com "
                    "seu conhecimento e deixe claro o que veio de onde.\n\n"
                    f"{material}\n"
                    "</material_do_aluno>"
                )
        except Exception:
            pass

    model, system_prompt = get_mentor_model(topic, force_coder=force_coder, custom_model=custom_model)

    # Nas trilhas com aula curada, tópico ainda sem aula cai no modelo do seletor
    # (Arena/Claude): o 3B local repete frases e inventa exemplos fora do tema.
    if (
        course in TRILHAS_CURADAS
        and custom_model is None
        and settings.USE_ARENA_AI
        and settings.ARENA_API_KEY
    ):
        model = settings.ARENA_MODEL

    # Personaliza a aula com o perfil do aluno e registra a aula aberta,
    # para o chat seguinte já saber o contexto sem ele explicar nada.
    save_current_lesson(topic, semester, module, course)
    system_prompt = f"{system_prompt}\n\n{build_mentor_context()}"

    async for token in stream_chat(
        message=lesson_prompt,
        model=model,
        system_prompt=system_prompt,
        history=None,
    ):
        yield token


def clean_and_parse_json(text: str) -> dict | None:
    """Extrai e limpa blocos JSON retornados pelo LLM de forma resiliente."""
    import json
    
    # 1. Tentar parse direto
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass
        
    # 2. Tentar encontrar padrão de bloco markdown ```json ... ``` ou apenas { ... }
    json_pattern = r"(?:```json\s*)?(\{.*?\})(?:\s*```)?"
    match = re.search(json_pattern, text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1).strip())
        except json.JSONDecodeError:
            pass
            
    # 3. Limpeza defensiva extrema: buscar os limites do objeto { ... }
    try:
        cleaned = text.strip()
        start_idx = cleaned.find('{')
        end_idx = cleaned.rfind('}')
        if start_idx != -1 and end_idx != -1:
            json_str = cleaned[start_idx:end_idx+1]
            return json.loads(json_str)
    except Exception:
        pass
        
    return None


async def validate_exercise_answer(
    exercise: str,
    student_answer: str,
    expected_concept: str,
    custom_model: str | None = None,
    course: str | None = None,
    complement: bool = False,
) -> dict:
    """
    Avalia a resposta do aluno de forma semântica (não busca resposta exata).
    
    Returns:
        Dict com: correct (bool), feedback (str), explanation (str), hint (str)
    """
    # Nas trilhas curadas o modelo local pequeno corrige mal (aceita resposta
    # errada e inventa justificativa). Sem modelo escolhido, usa o mesmo da aula.
    model = custom_model
    if model is None and course in TRILHAS_CURADAS and settings.USE_ARENA_AI and settings.ARENA_API_KEY:
        model = settings.ARENA_MODEL
    revisao = (
        "\n**Contexto:** esta é uma versão revisada pelo aluno DEPOIS de receber a "
        "correção. O trecho marcado como complemento é a resposta final dele: avalie "
        "se o conjunto agora demonstra o conceito, mesmo que o texto original ainda "
        "contenha o erro antigo.\n"
        if complement else ""
    )
    prompt = f"""Você é um avaliador pedagógico. Avalie a resposta do aluno ao exercício abaixo.
 
 **Exercício:**
 {exercise}
 
 **Conceito esperado:**
 {expected_concept}
 
 **Resposta do aluno:**
 {student_answer}
{revisao}
 Avalie se o aluno demonstrou compreensão do conceito. Seja generoso: valorize o raciocínio correto mesmo que a sintaxe seja imperfeita.
 
 Responda APENAS com JSON válido, sem texto extra, no formato:
 {{
   "correct": true ou false,
   "feedback": "Mensagem curta de 1 linha (parabéns ou encorajamento)",
   "explanation": "Explicação de 2-3 frases: se correto, reforce o conceito; se errado, explique o erro com analogia do cotidiano e mostre o raciocínio correto",
   "hint": "Dica parcial de 1 linha para ajudar sem revelar a resposta completa"
 }}"""

    content = await generate_full_chat(
        message=prompt,
        model=model or settings.MENTOR_MODEL,
    )

    parsed = clean_and_parse_json(content)
    if parsed is not None:
        return parsed

    # Fallback seguro
    return {
        "correct": False,
        "feedback": "Não foi possível avaliar a resposta automaticamente.",
        "explanation": "Por favor, tente reformular sua resposta ou peça uma dica.",
        "hint": "Releia o enunciado com calma e pense nos conceitos principais envolvidos.",
    }


async def generate_hint(
    exercise: str,
    student_answer: str | None = None,
    custom_model: str | None = None,
    course: str | None = None,
) -> dict:
    """
    Gera dica parcial para um exercício sem revelar a resposta completa.

    Returns:
        Dict com: hint (str)
    """
    model = custom_model
    if model is None and course in TRILHAS_CURADAS and settings.USE_ARENA_AI and settings.ARENA_API_KEY:
        model = settings.ARENA_MODEL
    context = f"\n\nTentativa atual do aluno: {student_answer}" if student_answer else ""

    prompt = f"""Você é um tutor pedagógico. Dê UMA dica construtiva para o exercício abaixo.

**Regra fundamental:** Oriente o raciocínio, mas NUNCA revele a resposta completa.

**Exercício:**
{exercise}{context}

Responda APENAS com JSON válido:
{{"hint": "Sua dica de 1-2 frases aqui, orientando o raciocínio sem entregar a solução"}}"""

    content = await generate_full_chat(
        message=prompt,
        model=model or settings.MENTOR_MODEL,
    )

    parsed = clean_and_parse_json(content)
    if parsed is not None:
        return parsed

    return {"hint": "Pense nos conceitos fundamentais do enunciado e tente dividir o problema em partes menores."}


async def discuss_exercise_correction(
    exercise: str,
    student_answer: str,
    expected_concept: str,
    correct: bool,
    correction: str | None,
    question: str,
    custom_model: str | None = None,
    course: str | None = None,
) -> dict:
    """
    Responde a dúvida do aluno depois da correção de um exercício.

    O aluno já viu o certo/errado; aqui ele pergunta por quê, pede um
    complemento ou quer um exemplo. O contexto da correção vai junto para o
    mentor não responder no vazio.
    """
    model = custom_model
    if model is None and course in TRILHAS_CURADAS and settings.USE_ARENA_AI and settings.ARENA_API_KEY:
        model = settings.ARENA_MODEL

    veredito = "correta" if correct else "incorreta"
    prompt = f"""Você é o mentor da ADSU. O aluno acabou de ter um exercício corrigido e está tirando uma dúvida sobre a correção.

**Exercício:**
{exercise}

**Conceito esperado:**
{expected_concept}

**Resposta do aluno:**
{student_answer}

**Resultado da correção:** {veredito}

**Feedback que o aluno recebeu:**
{correction or "(sem detalhes)"}

**Dúvida do aluno:**
{question}

Responda diretamente à dúvida, em português claro e sem jargão desnecessário.
- Se a resposta estava errada, aponte o erro específico e o raciocínio que faltou, sem repetir a correção inteira.
- Se o aluno pedir complemento, traga um exemplo concreto ou um caso limite que amplie o conceito.
- Se pedir para ir além, proponha um uso prático ou uma pergunta de acompanhamento.
- Nunca entregue o código pronto de um exercício de programação: explique o caminho.
Use no máximo 6 frases.

Responda APENAS com JSON válido:
{{"answer": "sua resposta aqui"}}"""

    content = await generate_full_chat(
        message=prompt,
        model=model or settings.MENTOR_MODEL,
    )

    parsed = clean_and_parse_json(content)
    if parsed is not None and isinstance(parsed.get("answer"), str):
        return parsed

    return {"answer": "Não consegui montar a explicação agora. Tente reformular a pergunta em uma frase."}
