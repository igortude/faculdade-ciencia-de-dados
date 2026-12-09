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
) -> str:
    """
    Constrói o prompt completo para geração de aula estruturada em 9 seções.

    Args:
        topic: Tópico da aula
        semester: Semestre no currículo (1-4)
        module: Módulo dentro do semestre
        lesson_type: Tipo de aula detectado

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

    prompt = f"""Gere uma aula completa e rica sobre o tópico abaixo para um aluno do Semestre {semester}, Módulo {module} do curso de Ciência de Dados.

**Tópico:** {topic}

**Maturidade Pedagógica e Rigor Matemático exigidos para o Semestre {semester}:**
{pedagogy_instruction}

**Instrução especial:** {instruction}

**OBRIGATÓRIO:** Estruture a aula exatamente nas 9 seções abaixo, usando os emojis e nomes exatos como cabeçalhos markdown (##).
**IMPORTANTE:** Nunca utilize cabeçalhos '## ' adicionais dentro do corpo de cada seção (como para criar passos ou subdivisões), pois o parser do frontend depende exclusivamente desses 9 delimitadores oficiais. Para quaisquer divisões internas ou passos, utilize estritamente '### ' (nível 3) ou listas ordenadas/não-ordenadas.

## 🎯 Objetivo da Aula
[O que o aluno vai aprender e por que isso é relevante na prática de Data Science. 2-3 frases motivadoras.]

## 💡 Conceito Intuitivo
[Analogia do cotidiano que explique o conceito sem usar jargão técnico. Seja criativo e use situações do dia a dia. 1 parágrafo + a analogia em destaque.]

## 📚 Explicação Técnica
[Definição formal com rigor adequado ao semestre {semester}. Apresente a teoria de forma progressiva, do mais simples ao mais complexo. Use exemplos concretos de Data Science.]

## 💻 Código Comentado
[Código Python completo e executável. CADA linha relevante deve ter comentário em português após o #. Use boas práticas. Mínimo 10 linhas de código real.]

## 📤 Output Esperado
[Mostre EXATAMENTE o que aparece no terminal/notebook quando o código acima é executado. Use bloco de código markdown.]

## 🧪 Exercício Guiado
[Exercício com PASSO A PASSO explícito. O aluno segue as instruções e pratica. Divida em 3-4 passos numerados. Inclua código parcial para completar.]

## 🏆 Exercício Independente
[Desafio para o aluno resolver sozinho. Mais complexo que o guiado. Enunciado claro com critério de sucesso. NÃO inclua a resposta.]

## 🔄 Revisão Rápida
[5 pontos-chave em bullet list para memorizar. Comece cada item com uma palavra de ação: "Lembre que...", "Use X quando...", "Evite Y porque...", etc.]

## ➡️ Próximo Passo
[O que estudar em seguência lógica e por quê. Mencione conceitos ou técnicas que dependem desta aula. 2-3 frases + 1 sugestão de exercício adicional.]

---
Comece a aula agora. Seja didático, encorajador e detalhado. Qualidade acima de velocidade."""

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

SUGGESTED_TOPICS: dict[int, list[dict]] = {
    1: [
        {"topic": "Variáveis e Tipos de Dados em Python", "module": 1, "icon": "🐍"},
        {"topic": "Listas, Dicionários e Tuplas em Python", "module": 1, "icon": "📋"},
        {"topic": "Estruturas de Controle: Condicionais e Loops em Python", "module": 1, "icon": "🔄"},
        {"topic": "Funções, Módulos e Escopo em Python", "module": 1, "icon": "⚙️"},
        {"topic": "Programação Orientada a Objetos com Python", "module": 2, "icon": "🏗️"},
        {"topic": "Estruturas de Dados Fundamentais (Pilhas, Filas e Recursão)", "module": 2, "icon": "🌳"},
        {"topic": "Algoritmos de Ordenação, Busca e Complexidade Big-O", "module": 2, "icon": "⚡"},
        {"topic": "Terminal, Git/GitHub e Organização de Projetos", "module": 3, "icon": "💻"},
        {"topic": "Manipulação de Arquivos e Formatos de Dados (JSON, CSV, XML)", "module": 3, "icon": "📄"},
        {"topic": "Introdução ao NumPy — Arrays e Operações Vetoriais", "module": 3, "icon": "🔢"},
        {"topic": "Visualização de Dados com Matplotlib", "module": 4, "icon": "📊"},
    ],
    2: [
        {"topic": "Análise Exploratória e Manipulação com Pandas", "module": 1, "icon": "🐼"},
        {"topic": "Limpeza, Tratamento e Pré-processamento de Dados", "module": 1, "icon": "🧹"},
        {"topic": "Consolidação de Dados: Merge, Join e Concatenação com Pandas", "module": 1, "icon": "🔗"},
        {"topic": "Geometria Analítica e Álgebra Vetorial para Ciência de Dados", "module": 2, "icon": "📐"},
        {"topic": "Fundamentos de Álgebra Linear: Sistemas Lineares, Matrizes e Autovalores", "module": 2, "icon": "📏"},
        {"topic": "Teoria de Probabilidade e Variáveis Aleatórias", "module": 2, "icon": "🎲"},
        {"topic": "Estatística Descritiva e Medidas de Tendência Central/Dispersão", "module": 2, "icon": "📈"},
        {"topic": "Modelagem de Dados Relacional: Entidades, Relacionamentos e Normalização", "module": 3, "icon": "🗺️"},
        {"topic": "SQL para Análise de Dados: Consultas, Filtros e Agrupamentos", "module": 3, "icon": "🗄️"},
        {"topic": "SQL Avançado: Joins complexos, Subqueries e Window Functions", "module": 3, "icon": "🔑"},
        {"topic": "Bancos de Dados NoSQL: Documentos (MongoDB) e Chave-Valor (Redis)", "module": 3, "icon": "🗃️"},
        {"topic": "Pipelines de Dados e ETL local com Python", "module": 4, "icon": "🔄"},
        {"topic": "Banco de Dados em Nuvem e modern data warehouses (BigQuery/Snowflake)", "module": 4, "icon": "☁️"},
    ],
    3: [
        {"topic": "Estatística Inferencial: Amostragem e Estimação de Parâmetros", "module": 1, "icon": "🎯"},
        {"topic": "Estatística Inferencial: Testes de Hipótese e p-valor", "module": 1, "icon": "📊"},
        {"topic": "Cálculo Diferencial para Aprendizado de Máquina: Derivadas e Otimização", "module": 2, "icon": "📉"},
        {"topic": "Regressão Linear Simples e Múltipla", "module": 2, "icon": "📈"},
        {"topic": "Regressão Logística para Problemas de Classificação", "module": 2, "icon": "🎯"},
        {"topic": "Algoritmos Baseados em Árvores: Árvores de Decisão e Random Forest", "module": 2, "icon": "🌳"},
        {"topic": "Support Vector Machines (SVM) e Algoritmos de Fronteira", "module": 2, "icon": "✂️"},
        {"topic": "Feature Engineering: Transformação, Escalonamento e Codificação de Variáveis", "module": 3, "icon": "⚗️"},
        {"topic": "Validação Cruzada, Ajuste de Hiperparâmetros e Métricas de Avaliação", "module": 3, "icon": "✅"},
        {"topic": "Redução de Dimensionalidade (PCA e t-SNE)", "module": 3, "icon": "🔍"},
        {"topic": "Clustering com K-Means e Algoritmos de Densidade (DBSCAN)", "module": 4, "icon": "🫧"},
        {"topic": "Visualização Científica de Dados Avançada com Seaborn", "module": 4, "icon": "🎨"},
        {"topic": "Storytelling com Dados e Apresentação de Insights", "module": 4, "icon": "🗣️"},
    ],
    4: [
        {"topic": "Introdução a Redes Neurais Artificiais e Retropropagação", "module": 1, "icon": "🧠"},
        {"topic": "Redes Neurais com TensorFlow e Keras", "module": 1, "icon": "🏗️"},
        {"topic": "Processamento de Imagens: Redes Neurais Convolucionais (CNNs)", "module": 1, "icon": "👁️"},
        {"topic": "Processamento de Linguagem Natural (NLP) Clássico e Vetorização de Texto", "module": 2, "icon": "💬"},
        {"topic": "Modelos de Linguagem baseados em Transformers e RAG (Retrieval-Augmented Generation)", "module": 2, "icon": "🤖"},
        {"topic": "Sistemas de Recomendação e Filtragem Colaborativa", "module": 2, "icon": "⭐"},
        {"topic": "Arquitetura de Dados Moderna: Data Lakes, Data Warehouses e Lakehouses", "module": 3, "icon": "🏛️"},
        {"topic": "Processamento de Big Data em Larga Escala (Introdução ao PySpark)", "module": 3, "icon": "🔥"},
        {"topic": "Orquestração de Pipelines de Dados com Apache Airflow", "module": 3, "icon": "⏰"},
        {"topic": "Deploy de Modelos de ML com APIs em FastAPI", "module": 4, "icon": "🚀"},
        {"topic": "MLOps: Versionamento, Monitoramento e Deriva de Modelos em Produção", "module": 4, "icon": "🏭"},
        {"topic": "Ética em Inteligência Artificial, Governança de Dados e LGPD", "module": 4, "icon": "⚖️"},
    ],
}
