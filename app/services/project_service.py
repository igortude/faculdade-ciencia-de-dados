"""
ADSU — Alternative Data Science University
Módulo de Geração de Projetos Autônomos (Fase 6).
Usa IA local para sugerir mini-projetos aplicados realistas a partir do currículo.
"""
import json
import logging
from datetime import datetime, timezone
from app.services.ollama_service import generate_full_chat
from app.services.database import save_project, get_active_project
from app.config import settings

logger = logging.getLogger("adsu.project")

# Fallbacks didáticos premium por tópico de Ciência de Dados
FALLBACK_PROJECTS = {
    "Setup": {
        "title": "Configuração de Ambiente Reprodutível de Ciência de Dados",
        "description": "Criar um repositório git modelo contendo a estrutura profissional de um projeto de Data Science, incluindo virtualenv configurado, arquivos gitignore adequados e um notebook Jupyter testando pacotes essenciais.",
        "objectives": [
            "Criar uma pasta de projeto organizada em subdiretórios (data, notebooks, src).",
            "Configurar um ambiente virtual limpo (.venv) e gerar um requirements.txt.",
            "Inicializar o repositório local com Git e criar um arquivo .gitignore adequado.",
            "Criar um notebook Jupyter que importa pandas, numpy, scikit-learn e plota um gráfico teste."
        ],
        "tips": "Utilize o comando 'pip freeze > requirements.txt' para registrar as versões exatas. No arquivo gitignore, garanta que a pasta .venv e arquivos gigantes de dados não sejam versionados.",
        "criteria": "O repositório do projeto deve possuir um arquivo README.md explicativo, um requirements.txt funcional, pasta organizada e um notebook teste executado sem erros.",
        "dataset_name": "Nenhum (Projeto de Infraestrutura)",
        "dataset_url": ""
    },
    "Regressão Linear": {
        "title": "Predição de Preços de Casas com Regressão Linear",
        "description": "Construir um modelo preditivo linear para calcular o preço de venda de residências com base em suas características físicas, como número de quartos, área útil e localização.",
        "objectives": [
            "Carregar e explorar o dataset Boston Housing ou similar.",
            "Realizar análise exploratória (EDA) identificando correlações lineares com o preço.",
            "Dividir os dados em treino e teste com scikit-learn.",
            "Treinar uma Regressão Linear e avaliar usando MSE, RMSE e R²."
        ],
        "tips": "Utilize 'sns.heatmap' para visualizar quais variáveis têm maior correlação positiva ou negativa com os preços. Remova variáveis com alta colinearidade.",
        "criteria": "O notebook deve conter análise de correlação linear, modelo linear treinado, plot de resíduos (erros) e métrica R² final avaliada no conjunto de teste.",
        "dataset_name": "Boston Housing Dataset",
        "dataset_url": "https://raw.githubusercontent.com/selva86/datasets/master/BostonHousing.csv"
    },
    "Regressão Logística": {
        "title": "Classificação de Evasão de Clientes (Churn Telecom)",
        "description": "Construir um modelo de classificação binária para prever se um cliente irá cancelar os serviços de assinatura de telecomunicações usando histórico de consumo e perfil demográfico.",
        "objectives": [
            "Tratar variáveis categóricas usando One-Hot Encoding ou Label Encoding.",
            "Lidar com classes desbalanceadas utilizando estratificação de treino/teste.",
            "Treinar uma Regressão Logística com scikit-learn.",
            "Avaliar o modelo usando Matriz de Confusão, F1-Score e Curva ROC-AUC."
        ],
        "tips": "Normalizar as variáveis numéricas com StandardScaler antes do treinamento. A regressão logística se beneficia muito de dados na mesma escala.",
        "criteria": "O notebook deve conter codificação de categóricas, escalonamento numérico, regressão logística treinada e relatório de classificação contendo Precision, Recall e AUC.",
        "dataset_name": "Telco Customer Churn Dataset",
        "dataset_url": "https://raw.githubusercontent.com/datasets/telecom-churn-prediction/master/telecom_churn.csv"
    },
    "Default": {
        "title": "Análise Exploratória e Modelagem Preditiva Prática",
        "description": "Desenvolver uma análise fim a fim (E2E) em um notebook Jupyter cobrindo importação, higienização de dados, engenharia de atributos e modelagem com scikit-learn.",
        "objectives": [
            "Carregar o dataset e tratar valores nulos ou duplicados.",
            "Criar pelo menos duas novas colunas derivadas usando engenharia de atributos.",
            "Treinar um classificador ou regressor apropriado ao problema.",
            "Plotar a importância das features do modelo."
        ],
        "tips": "Explicar em células markdown cada decisão tomada no tratamento dos dados. A clareza narrativa em portfólios vale tanto quanto a precisão técnica.",
        "criteria": "Código limpo, estruturado, sem erros de compilação, com gráficos de análise exploratória e validação robusta no teste.",
        "dataset_name": "Iris Data Repository",
        "dataset_url": "https://archive.ics.uci.edu/ml/machine-learning-databases/iris/iris.data"
    }
}

def get_fallback_project(topic_id: str) -> dict:
    """Busca um fallback didático premium baseado no tópico estudado."""
    for key, data in FALLBACK_PROJECTS.items():
        if key.lower() in topic_id.lower():
            return data.copy()
    return FALLBACK_PROJECTS["Default"].copy()

async def generate_project_for_topic(topic_id: str, lesson_content: str = "") -> dict:
    """
    Gera um mini-projeto de portfólio para o aluno baseado no tópico da aula.
    Garante persistência imediata e fallback resiliente.
    """
    # 1. Verifica se já existe um projeto ativo (pending) para este tópico no banco
    existing = get_active_project(topic_id)
    if existing:
        logger.info(f"Retornando projeto ativo existente para o tópico: {topic_id}")
        return existing

    # 2. Constrói o prompt para o LLM
    prompt_content = f"""
    O aluno concluiu com sucesso o tópico: '{topic_id}' no ADSU.
    Conteúdo estudado:
    {lesson_content[:2000]}
    
    Crie um mini-projeto de portfólio prático, realista e extremamente didático que permita ao aluno aplicar este conteúdo na prática em um Jupyter Notebook.
    """
    
    system_prompt = """Você é um Arquiteto de Projetos de Ciência de Dados do ADSU.
Sua tarefa é sugerir um mini-projeto de portfólio prático, realista e didático com base no tópico de estudo e conteúdo conceitual fornecido.
O projeto deve ser factível de ser construído em um Jupyter Notebook individual e deve indicar datasets reais públicos ou de fácil geração.
Responda ESTRITAMENTE em formato JSON contendo exatamente as chaves:
- title: Título elegante do projeto
- description: Breve resumo executivo explicativo
- objectives: Array de strings contendo de 3 a 5 metas conceituais/práticas
- tips: Principais dicas de implementação
- criteria: Critérios de conclusão objetivos
- dataset_name: Nome do dataset sugerido (ex: Titanic, Iris)
- dataset_url: URL direta para download ou descrição do dataset
"""

    model = settings.MENTOR_MODEL
    logger.info(f"Solicitando geração de projeto para {topic_id} usando o modelo {model}")
    
    project_data = None
    
    try:
        # Chamada assíncrona ao LLM local usando JSON format
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt_content}
        ]
        
        response_text = await generate_full_chat(
            messages=messages,
            model=model,
            response_format={"type": "json_object"}
        )
        
        # Faz parse do JSON
        data = json.loads(response_text)
        
        # Validação de chaves obrigatórias
        required_keys = ["title", "description", "objectives", "tips", "criteria"]
        if all(key in data for key in required_keys):
            project_data = {
                "title": str(data["title"]),
                "description": str(data["description"]),
                "objectives": list(data["objectives"]),
                "tips": str(data["tips"]),
                "criteria": str(data["criteria"]),
                "dataset_name": str(data.get("dataset_name", "")),
                "dataset_url": str(data.get("dataset_url", ""))
            }
            logger.info("Projeto gerado com sucesso via LLM local.")
        else:
            logger.warning("Resposta do LLM faltou campos obrigatórios. Ativando fallback.")
            
    except Exception as e:
        logger.error(f"Erro ao gerar projeto via LLM: {e}. Usando fallback didático.")

    # 3. Caso o LLM falhe ou não responda adequadamente, utiliza o fallback premium
    if not project_data:
        project_data = get_fallback_project(topic_id)
        logger.info("Utilizando fallback de alta qualidade de projetos.")

    # 4. Salva o projeto gerado no banco SQLite e retorna
    project_id = save_project(
        topic_id=topic_id,
        title=project_data["title"],
        description=project_data["description"],
        objectives_list=project_data["objectives"],
        tips=project_data["tips"],
        criteria=project_data["criteria"],
        dataset_name=project_data.get("dataset_name"),
        dataset_url=project_data.get("dataset_url"),
        status='pending'
    )
    
    project_data["project_id"] = project_id
    project_data["topic_id"] = topic_id
    project_data["status"] = "pending"
    
    return project_data
