"""
Gerador de prompts estruturados para aulas da ADSU.
- Tipos de aula: CONCEPTUAL, CODING, MIXED
- Templates de prompt com as 9 seções obrigatórias
- Detecção automática do tipo de aula pelo tópico
"""
from enum import Enum


class LessonType(str, Enum):
    """Tipos de aula baseados no conteúdo predominante."""
    CONCEPTUAL = "conceptual"   # Teoria, estatística, conceitos abstratos
    CODING = "coding"           # Código Python, bibliotecas, implementação
    MIXED = "mixed"             # Teoria + prática equilibrados


# Palavras-chave para detecção de tipo de aula
_CODING_KEYWORDS = [
    "pandas", "numpy", "matplotlib", "seaborn", "sklearn", "scikit",
    "plotly", "scipy", "tensorflow", "pytorch", "keras",
    "função", "código", "script", "loop", "lista", "dicionário",
    "classe", "objeto", "api", "json", "csv", "dataframe", "array",
    "implementar", "programar", "algorithm", "algoritmo",
    "for", "while", "if", "lambda", "comprehension",
    "pip", "instalar", "biblioteca", "módulo",
]

_CONCEPTUAL_KEYWORDS = [
    "estatística", "probabilidade", "teoria", "conceito", "definição",
    "fundamento", "história", "o que é", "por que", "quando usar",
    "bias", "variância", "overfitting", "underfitting",
    "hipótese", "distribuição", "correlação", "causalidade",
    "p-valor", "intervalo de confiança", "teste", "inferência",
]


def detect_lesson_type(topic: str) -> LessonType:
    """
    Detecta o tipo de aula com base no tópico informado.

    Args:
        topic: String com o tópico da aula

    Returns:
        LessonType enum
    """
    topic_lower = topic.lower()

    coding_score = sum(1 for kw in _CODING_KEYWORDS if kw in topic_lower)
    conceptual_score = sum(1 for kw in _CONCEPTUAL_KEYWORDS if kw in topic_lower)

    if coding_score > conceptual_score:
        return LessonType.CODING
    elif conceptual_score > coding_score:
        return LessonType.CONCEPTUAL
    return LessonType.MIXED


def build_lesson_prompt(
    topic: str,
    semester: int = 1,
    module: int = 1,
    lesson_type: LessonType = LessonType.MIXED,
    course: str = "data-science",
    variante: int = 0,
    resumo_anterior: str | None = None,
    aula_base: str | None = None,
) -> str:
    """
    Constrói o prompt completo para geração de aula estruturada em 9 seções.

    Args:
        topic: Tópico da aula
        semester: Semestre (Ciência de Dados) ou estágio (Engenharia de IA)
        module: Módulo dentro do semestre/estágio
        lesson_type: Tipo de aula detectado
        course: Trilha que está gerando a aula ("data-science" | "ai-engineering")
        variante: Número da versão quando o aluno pede outra explicação (0 = primeira)
        resumo_anterior: Resumo da versão que o aluno achou confusa
        aula_base: Aula curada de referência, quando a trilha tem uma

    Returns:
        Prompt formatado para envio ao LLM
    """
    # Mapeamento pedagógico e de rigor matemático por semestre para uma escada de aprendizado suave
    semester_pedagogy = {
        1: (
            "Nível do Aluno: INICIANTE ABSOLUTO em matemática e programação.\n"
            "- Evite completamente fórmulas matemáticas complexas ou notações algébricas abstratas.\n"
            "- Use apenas aritmética simples e intuição visual/geométrica.\n"
            "- Se precisar introduzir um termo matemático, explique-o usando analogias muito simples do cotidiano."
        ),
        2: (
            "Nível do Aluno: INTERMEDIÁRIO EM TRANSIÇÃO (Aprendendo Estatística e Álgebra Linear básica).\n"
            "- Introduza conceitos de vetores, matrizes, probabilidades e estatística descritiva.\n"
            "- Sempre que apresentar uma fórmula matemática, explique detalhadamente o que CADA símbolo significa passo a passo em português simples.\n"
            "- Use exemplos práticos com dados reais para demonstrar a aplicação da matemática."
        ),
        3: (
            "Nível do Aluno: APLICADO (Estudando Modelos de Machine Learning Clássico).\n"
            "- Apresente as equações fundamentais por trás dos algoritmos (ex: equação da reta na Regressão Linear, entropia na Árvore de Decisão).\n"
            "- Escreva as fórmulas de maneira formal usando formatação LaTeX.\n"
            "- Explique a intuição matemática (ex: 'o gradiente descendente é como descer uma montanha com neblina passo a passo') antes de formalizar a derivada correspondente."
        ),
        4: (
            "Nível do Aluno: AVANÇADO (Estudando Deep Learning e MLOps).\n"
            "- Rigor científico completo. Use conceitos de cálculo multivariável e álgebra linear avançada (ex: retropropagação de erros, tensores de pesos).\n"
            "- Apresente fórmulas em LaTeX de maneira formal e detalhe como cada conceito matemático se traduz exatamente nas linhas de código Python correspondentes."
        ),
    }

    if course == "technical-english":
        # Trilha de inglês técnico: aula em português, material em inglês.
        stage_name = "Módulo"
        course_label = "da trilha de Inglês técnico (leitura, erro e escrita)"
        domain = "Inglês técnico para IA"
        pedagogy_instruction = (
            "Nível do Aluno: sabe pouco inglês, mas já programa um pouco.\n"
            "- Explique SEMPRE em português; o material de estudo (trechos de doc, "
            "mensagens de erro, prompts) fica em inglês.\n"
            "- Ao citar uma frase em inglês, coloque a tradução logo ao lado, em uma "
            "linha separada, e destaque as palavras-chave da estrutura.\n"
            "- Nunca traduza palavra por palavra: ensine a reconhecer o que a frase "
            "pede (verbo, objeto, condição).\n"
            "- Nos exercícios, pode pedir resposta em inglês, mas diga o que se espera "
            "e não cobre ortografia além do que muda o sentido.\n"
            "- Dentro de '📚 Explicação Técnica', inclua a subseção '### 🧾 Glossário do módulo' "
            "com os termos novos, um por linha, com tradução curta."
        )
    elif course == "ai-engineering":
        # Trilha de Engenharia de IA, adaptada para quem nunca estudou IA.
        stage_name = "Estágio"
        course_label = "da trilha de Engenharia de IA (adaptada para iniciante absoluto)"
        domain = "Engenharia de IA"
        pedagogy_instruction = (
            "Nível do Aluno: LEIGO TOTAL em IA e em engenharia de software.\n"
            "- Antes de usar QUALQUER termo técnico (LLM, token, contexto, embedding, vetor, "
            "RAG, agente, API, banco vetorial, prompt), explique em 1 frase como se fosse para "
            "alguém de outra área.\n"
            "- Comece sempre pela intuição e por uma analogia do cotidiano; só depois o termo técnico.\n"
            "- Se aparecer matemática, diga o que cada símbolo faz na prática, sem exigir conta.\n"
            "- Conecte cada conceito à pergunta: 'por que um Engenheiro de IA precisa disso?'.\n"
            "- Dentro de '📚 Explicação Técnica', inclua a subseção '### 🧾 Glossário do módulo' "
            "com os termos novos, um por linha, definidos de forma simples."
        )
    else:
        stage_name = "Semestre"
        course_label = "do curso de Ciência de Dados"
        domain = "Data Science"
        pedagogy_instruction = semester_pedagogy.get(semester, semester_pedagogy[1])

    # Instrução específica por tipo de aula
    type_instructions = {
        LessonType.CODING: (
            "Esta é uma aula PRÁTICA de código. "
            "Priorize exemplos funcionais, comentários detalhados em cada linha relevante, "
            "e certifique-se de que o código seja executável sem modificações. "
            "Use pandas, numpy ou a biblioteca mais adequada ao contexto. "
            "Inclua o output exato que aparece no terminal quando o código é executado."
        ),
        LessonType.CONCEPTUAL: (
            "Esta é uma aula TEÓRICA de conceito. "
            "Priorize analogias do cotidiano antes da formalização técnica. "
            "Explique o 'porquê' antes do 'como'. "
            "Inclua pelo menos 2 analogias diferentes para reforçar o conceito. "
            "O código pode ser simples (demonstrativo), não precisa ser extenso."
        ),
        LessonType.MIXED: (
            "Esta é uma aula MISTA que une teoria e prática. "
            "Equilibre a explicação conceitual com exemplos de código. "
            "Comece com a intuição, avance para a teoria formal, e consolide com código prático."
        ),
    }

    instruction = type_instructions[lesson_type]

    # Seção de código: na trilha de IA para iniciante nem todo tópico é de
    # programação. Exigir 10 linhas de código força o modelo a inventar um
    # exemplo fora do assunto (já aconteceu: aula sobre a profissão virou
    # regressão com pandas), então a seção fica opcional/ilustrativa.
    if course in ("ai-engineering", "technical-english") and lesson_type != LessonType.CODING:
        code_section = (
            "[Se o tópico NÃO for de programação, escreva um exemplo mínimo (2 a 5 linhas) "
            "que ilustre a ideia — pode ser pseudocódigo, uma chamada simples ou uma tabela. "
            "NUNCA invente dataset, CSV ou modelo sem relação com o tópico. "
            "Se for conceitual puro, escreva uma frase: 'Neste módulo não há código: o foco é entender X.']"
        )
        output_section = (
            "[Mostre o que o aluno veria ao rodar o exemplo. Se não houver código, mostre o "
            "resultado esperado em texto — por exemplo, o que o sistema responde.]"
        )
    else:
        code_section = (
            "[Código Python completo e executável. CADA linha relevante deve ter comentário "
            "em português após o #. Use boas práticas. Mínimo 10 linhas de código real.]"
        )
        output_section = (
            "[Mostre EXATAMENTE o que aparece no terminal/notebook quando o código acima é "
            "executado. Use bloco de código markdown.]"
        )

    if course in ("ai-engineering", "technical-english"):
        explanation_section = (
            "[Explique em linguagem simples, do mais fácil ao mais difícil. Termine esta seção "
            "com um bloco exatamente assim:\n"
            "### 🧾 Glossário do módulo\n"
            "- **Termo:** definição em uma frase, sem jargão.\n"
            "Liste TODOS os termos técnicos que você usou acima, um por linha, com no mínimo 3 termos.]"
        )
    else:
        explanation_section = (
            f"[Definição formal com rigor adequado ao {stage_name.lower()} {semester}. Apresente a "
            f"teoria de forma progressiva, do mais simples ao mais complexo. Use exemplos concretos "
            f"de {domain}.]"
        )

    prompt = f"""Gere uma aula completa e rica sobre o tópico abaixo para um aluno do {stage_name} {semester}, Módulo {module} {course_label}.

**Tópico:** {topic}

**Maturidade Pedagógica e Rigor exigidos para o {stage_name} {semester}:**
{pedagogy_instruction}

**Instrução especial:** {instruction}

**OBRIGATÓRIO:** Estruture a aula exatamente nas 9 seções abaixo, usando os emojis e nomes exatos como cabeçalhos markdown (##).
**IMPORTANTE:** Nunca utilize cabeçalhos '## ' adicionais dentro do corpo de cada seção (como para criar passos ou subdivisões), pois o parser do frontend depende exclusivamente desses 9 delimitadores oficiais. Para quaisquer divisões internas ou passos, utilize estritamente '### ' (nível 3) ou listas ordenadas/não-ordenadas.

## 🎯 Objetivo da Aula
[O que o aluno vai aprender e por que isso é relevante na prática de {domain}. 2-3 frases motivadoras.]

## 💡 Conceito Intuitivo
[Analogia do cotidiano que explique o conceito sem usar jargão técnico. Seja criativo e use situações do dia a dia. 1 parágrafo + a analogia em destaque.]

## 📚 Explicação Técnica
{explanation_section}

## 💻 Código Comentado
{code_section}

## 📤 Output Esperado
{output_section}

## 🧪 Exercício Guiado
[Exercício com PASSO A PASSO explícito. O aluno segue as instruções e pratica. Divida em 3-4 passos numerados. Inclua código parcial para completar.]

## 🏆 Exercício Independente
[Desafio para o aluno resolver sozinho. Mais complexo que o guiado. Enunciado claro com critério de sucesso. NÃO inclua a resposta.]

## 🔄 Revisão Rápida
[5 pontos-chave em bullet list para memorizar. Comece cada item com uma palavra de ação: "Lembre que...", "Use X quando...", "Evite Y porque...", etc.]

## ➡️ Próximo Passo
[O que estudar em seguência lógica e por quê. Mencione conceitos ou técnicas que dependem desta aula. 2-3 frases + 1 sugestão de exercício adicional.]

---

**REGRA SOBRE MATERIAL DE REFERÊNCIA:** se o texto trouxer um bloco `<material_do_aluno>`, ele é REFERÊNCIA, não parte da aula. Nunca copie, continue ou repita o texto dele, e nunca escreva as tags. Use só para conferir fatos e, no máximo, citar o título da fonte.

Comece a aula agora. Seja didático, encorajador e detalhado. Qualidade acima de velocidade."""

    # O aluno leu uma versão e não entendeu. A próxima precisa ser de fato
    # outra explicação, não o mesmo texto com palavras trocadas.
    if variante:
        prompt += (
            f"\n\n<reescrita>\n"
            f"Esta é a VERSÃO {variante} desta aula. O aluno já leu a versão anterior e "
            "pediu outra explicação porque o texto não ficou claro.\n"
            "Regras desta reescrita:\n"
            "- Mesmo tópico, mesmo nível e as mesmas 9 seções; não resuma nem encurte.\n"
            "- Troque a analogia central, os exemplos, os dados e o exercício. Não reaproveite frases.\n"
            "- Reorganize a explicação: comece pelo erro ou pela confusão mais comum e desmonte-a.\n"
            "- Se a versão anterior seguiu uma ordem, siga outra; seja mais concreto e passo a passo.\n"
            "- Não mencione na aula que existe uma 'versão anterior'.\n"
        )
        if resumo_anterior:
            prompt += (
                "\nResumo da versão anterior (use só para NÃO repetir):\n"
                f"{resumo_anterior}\n"
            )
        if aula_base:
            prompt += (
                "\n<material_base>\n"
                "Texto de referência da trilha sobre este tópico. O conteúdo factual está "
                "correto: reescreva-o com outra didática, sem copiar frases e sem "
                "contradizer os fatos.\n\n"
                f"{aula_base}\n"
                "</material_base>\n"
            )
        prompt += "</reescrita>\n"

    return prompt


def build_topic_prompt(topic: str) -> str:
    """
    Prompt para o Mentor detalhar um tópico específico de forma acessível.
    Usado para explicações rápidas no chat, não aulas completas.

    Args:
        topic: Tópico a detalhar

    Returns:
        Prompt formatado
    """
    return (
        f"Explique o conceito '{topic}' de forma acessível para alguém que está "
        f"começando em Ciência de Dados. Use uma analogia do cotidiano primeiro, "
        f"depois a definição técnica, e finalize com um exemplo prático em Python se aplicável. "
        f"Seja conciso (máximo 300 palavras) mas completo."
    )


# ---------------------------------------------------------------------------
# Tópicos sugeridos por semestre (catálogo inicial)
# ---------------------------------------------------------------------------

# Ordem de estudo — revisitada em 12/2026.
#
# Princípios (ver docs/CURRICULO.md):
#   1. Produtividade primeiro: em 10 aulas ele já lê um CSV, limpa e faz um gráfico.
#   2. Matemática just-in-time: cada conceito entra imediatamente antes da técnica
#      que precisa dele — nunca como um "semestre de matemática" isolado.
#   3. Mercado primeiro no 1º ano: Python, Excel, SQL, Git, inglês e estatística
#      descritiva antes de OOP, recursão, SVM ou Big Data.
#   4. Espiral: Pandas → SQL → ML revisitam os mesmos conceitos com mais profundidade.
#   5. Cada semestre termina em um projeto entregável (portfólio).
SUGGESTED_TOPICS: dict[int, list[dict]] = {
    # 1º semestre — "analista funcional": consegue pegar dados brutos e responder
    # uma pergunta com número e gráfico.
    1: [
        {"topic": "Variáveis, Tipos de Dados e Operações em Python", "module": 1, "icon": "🐍"},
        {"topic": "Listas, Dicionários e Tuplas em Python", "module": 1, "icon": "📋"},
        {"topic": "Condicionais, Loops e Comprehensions em Python", "module": 1, "icon": "🔄"},
        {"topic": "Funções, Módulos e Escopo em Python", "module": 1, "icon": "⚙️"},
        {"topic": "Leitura de Erros e Depuração de Código", "module": 1, "icon": "🐛"},
        {"topic": "Terminal, Git/GitHub e Organização de Projetos", "module": 2, "icon": "💻"},
        {"topic": "Manipulação de Arquivos e Formatos de Dados (CSV, JSON)", "module": 2, "icon": "📄"},
        {"topic": "Excel e Planilhas para Análise de Dados", "module": 2, "icon": "📗"},
        {"topic": "Do Excel ao Pandas: Primeiros DataFrames", "module": 2, "icon": "🐼"},
        {"topic": "Estatística Descritiva Aplicada a Dados Reais", "module": 2, "icon": "📈"},
        {"topic": "Visualização de Dados com Matplotlib", "module": 3, "icon": "📊"},
        {"topic": "Inglês Técnico e Leitura de Documentação", "module": 3, "icon": "🌍"},
        {"topic": "Bancos de Dados Relacionais: Tabelas, Chaves e Normalização", "module": 3, "icon": "🗺️"},
        {"topic": "SQL Básico: SELECT, WHERE, ORDER BY e GROUP BY", "module": 4, "icon": "🗄️"},
        {"topic": "SQL Intermediário: JOINs, Subqueries e Agregações", "module": 4, "icon": "🔑"},
        {"topic": "Projeto 1: Do CSV ao Insight (análise exploratória completa)", "module": 4, "icon": "🏁"},
    ],
    # 2º semestre — "analista que decide": análise profunda, estatística
    # inferencial e a matemática que o pandas esconde.
    2: [
        {"topic": "Pandas: Indexação, Filtros e Transformações", "module": 1, "icon": "🐼"},
        {"topic": "Limpeza e Tratamento de Dados (nulos, tipos e duplicatas)", "module": 1, "icon": "🧹"},
        {"topic": "Consolidação de Dados: Merge, Join e Concatenação com Pandas", "module": 1, "icon": "🔗"},
        {"topic": "Agrupamentos e Tabelas Dinâmicas com Pandas", "module": 1, "icon": "📋"},
        {"topic": "Programação Orientada a Objetos Aplicada a Dados", "module": 1, "icon": "🏗️"},
        {"topic": "Probabilidade e Distribuições: intuição antes da fórmula", "module": 2, "icon": "🎲"},
        {"topic": "Amostragem e Teorema Central do Limite", "module": 2, "icon": "🎯"},
        {"topic": "Intervalos de Confiança", "module": 2, "icon": "📏"},
        {"topic": "Testes de Hipótese e p-valor (e quando eles enganam)", "module": 2, "icon": "✅"},
        {"topic": "Correlação, Causalidade e Vieses de Análise", "module": 2, "icon": "🔍"},
        {"topic": "Álgebra Linear para Dados: Vetores e Matrizes", "module": 3, "icon": "📐"},
        {"topic": "NumPy: Arrays e Operações Vetoriais", "module": 3, "icon": "🔢"},
        {"topic": "Performance e Complexidade: por que vetorizar é mais rápido", "module": 3, "icon": "⚡"},
        {"topic": "Introdução ao Cálculo: Derivadas e Otimização", "module": 3, "icon": "📉"},
        {"topic": "Dashboards Interativos com Plotly e Streamlit", "module": 4, "icon": "📟"},
        {"topic": "Storytelling com Dados e Apresentação de Insights", "module": 4, "icon": "🗣️"},
        {"topic": "Projeto 2: Análise com Hipótese e Dashboard", "module": 4, "icon": "🏁"},
    ],
    # 3º semestre — "machine learning que resolve problema": um modelo
    # entendido a fundo antes de virar colecionador de algoritmos.
    3: [
        {"topic": "O que é Machine Learning e por que modelos falham", "module": 1, "icon": "🤖"},
        {"topic": "Preparação de Dados para ML: treino, teste e vazamento de dados", "module": 1, "icon": "🧪"},
        {"topic": "Regressão Linear: a reta, o erro e a interpretação", "module": 1, "icon": "📈"},
        {"topic": "Métricas de Regressão: MAE, RMSE e R²", "module": 1, "icon": "📐"},
        {"topic": "Regressão Logística e Probabilidade de Classe", "module": 2, "icon": "🎯"},
        {"topic": "Métricas de Classificação: matriz de confusão, precisão, recall e AUC", "module": 2, "icon": "📊"},
        {"topic": "Árvores de Decisão e Random Forest", "module": 2, "icon": "🌳"},
        {"topic": "Feature Engineering e Seleção de Variáveis", "module": 2, "icon": "⚙️"},
        {"topic": "K-Means e Segmentação de Clientes", "module": 3, "icon": "🫧"},
        {"topic": "PCA e Redução de Dimensionalidade", "module": 3, "icon": "🔍"},
        {"topic": "Validação Cruzada e Ajuste de Hiperparâmetros", "module": 3, "icon": "🧭"},
        {"topic": "Viés, Variância e Ética em Modelos (LGPD aplicada)", "module": 3, "icon": "⚖️"},
        {"topic": "Do Modelo ao Produto: API de predição com FastAPI", "module": 4, "icon": "🚀"},
        {"topic": "Projeto 3: Modelo de Churn de Ponta a Ponta", "module": 4, "icon": "🏁"},
    ],
    # 4º semestre — "dados em escala + IA moderna + empregabilidade".
    4: [
        {"topic": "Redes Neurais: neurônio, camadas e retropropagação", "module": 1, "icon": "🧠"},
        {"topic": "Redes Neurais com PyTorch", "module": 1, "icon": "🏗️"},
        {"topic": "Visão Computacional com CNNs", "module": 1, "icon": "👁️"},
        {"topic": "NLP: transformando texto em números", "module": 2, "icon": "💬"},
        {"topic": "Transformers e LLMs: como funcionam e como usar", "module": 2, "icon": "🤖"},
        {"topic": "RAG: conectando LLMs aos seus próprios dados", "module": 2, "icon": "📚"},
        {"topic": "Uso Responsável de IA Generativa: alucinação, custo e privacidade", "module": 2, "icon": "🛡️"},
        {"topic": "Arquitetura de Dados: Data Lake, Warehouse e Lakehouse", "module": 3, "icon": "🏛️"},
        {"topic": "Cloud para Data Science: BigQuery, Snowflake e AWS/GCP", "module": 3, "icon": "☁️"},
        {"topic": "Pipelines de Dados e ETL com Python", "module": 3, "icon": "🔄"},
        {"topic": "Orquestração e Big Data: Airflow e PySpark (introdução)", "module": 3, "icon": "🔥"},
        {"topic": "MLOps: Deploy, Monitoramento e Deriva de Modelos", "module": 4, "icon": "🏭"},
        {"topic": "Portfólio, GitHub e Currículo para Vagas de Dados", "module": 4, "icon": "🎓"},
        {"topic": "Projeto Final: Portfólio Completo e Apresentação", "module": 4, "icon": "🏁"},
    ],
}
