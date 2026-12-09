# 06-SPEC.md — Especificação Técnica da Fase 6

## Fase 6: Projetos & Portfolio

Esta especificação define a arquitetura para a geração autônoma de mini-projetos aplicados de Ciência de Dados, persistência em SQLite, e visualização em uma tela premium de portfólio estudantil.

---

## 1. Arquitetura de Dados (SQLite)

Criaremos a tabela `projects` para armazenar o estado das atribuições e o portfólio consolidado do aluno:

```sql
CREATE TABLE IF NOT EXISTS projects (
    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic_id TEXT NOT NULL,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    objectives TEXT NOT NULL,          -- JSON Array serializado
    tips TEXT NOT NULL,                -- Dicas de implementação
    criteria TEXT NOT NULL,            -- Critérios de conclusão
    dataset_name TEXT,                 -- Dataset sugerido (ex: Titanic, Iris)
    dataset_url TEXT,                  -- URL ou instrução de download
    status TEXT NOT NULL DEFAULT 'pending', -- 'pending', 'completed'
    created_at TEXT NOT NULL,          -- ISO data de geração
    completed_at TEXT,                 -- ISO data de entrega
    student_notes TEXT,                -- Comentários / aprendizados do aluno
    github_url TEXT                    -- Link opcional do repositório do projeto
);
```

---

## 2. Agente de Projetos (LLM prompt)

Implementado no `app/services/project_service.py`. A IA `qwen3:8b` será instruída a atuar como um **Arquiteto de Soluções de Data Science** e gerar um projeto estruturado em formato JSON:

```json
{
  "title": "Análise Preditiva de Evasão de Clientes (Churn)",
  "description": "Desenvolver um modelo de classificação para prever quais clientes de uma telecom estão prestes a cancelar o serviço, usando dados demográficos e de consumo.",
  "objectives": [
    "Carregar e limpar um dataset de telecomunicações.",
    "Realizar análise exploratória (EDA) identificando correlações com o churn.",
    "Treinar um classificador (Regressão Logística ou Random Forest) utilizando scikit-learn.",
    "Avaliar o modelo com matriz de confusão e curva ROC-AUC."
  ],
  "tips": "Utilize a biblioteca Pandas para tratamento de valores nulos e ordene as variáveis mais correlacionadas com o churn antes de treinar o classificador. Experimente com StandardScaler.",
  "criteria": "O notebook de análise deve conter visualizações de correlação, um modelo treinado com acurácia balanceada e um relatório contendo as 3 principais variáveis indutoras de churn.",
  "dataset_name": "Telco Customer Churn Dataset",
  "dataset_url": "https://www.kaggle.com/datasets/blastchar/telco-customer-churn"
}
```

### Prompt de Sistema
```text
Você é um Arquiteto de Projetos de Ciência de Dados do ADSU.
Sua tarefa é sugerir um mini-projeto de portfólio prático, realista e extremamente didático com base no tópico estudado pelo aluno e no conteúdo conceitual fornecido.
O projeto deve ser factível de ser construído em um Jupyter Notebook individual e deve conter datasets reais públicos ou de fácil geração sintética.
Você deve responder ESTRITAMENTE em formato JSON estruturado com os campos: title, description, objectives (array de strings), tips, criteria, dataset_name e dataset_url.
```

---

## 3. Endpoints de API (`app/routers/projects.py`)

*   `GET /api/projects/suggested/{topic_id}`
    *   Busca um projeto existente ou gera um novo via LLM para o tópico da aula e o salva como `pending` no SQLite.
*   `GET /api/projects/active`
    *   Retorna o projeto que está atualmente pendente/em andamento.
*   `GET /api/projects/portfolio`
    *   Retorna a lista de todos os projetos com status `'completed'`.
*   `POST /api/projects/complete`
    *   JSON Payload: `{ "project_id": int, "student_notes": str, "github_url": str }`
    *   Marca o status como `'completed'`, registra a data de término e adiciona notas ao portfólio.

---

## 4. UI / UX Layout Premium

### A. Painel de Projetos Sugeridos
Card de vidro holográfico exibindo:
*   Título do projeto e insígnia do tópico.
*   Dificuldade estimada e tempo sugerido.
*   Descrição executiva do projeto.
*   Checklist dinâmico de objetivos conceituais.
*   Dicas de implementação e link direto do dataset sugerido.
*   Formulário pop-over para conclusão: notas do aluno + URL do repositório GitHub.

### B. Galeria de Portfólio Estilo Dashboard
*   Lista em grid dos mini-projetos finalizados.
*   Data de conclusão elegante.
*   Tags de tópicos integradas.
*   Visualizador das anotações de estudo salvas e atalho para o repositório GitHub do aluno.

---

## 5. Critérios de UAT (Aceitação)

*   **UAT-01**: A conclusão de qualquer aula permite gerar automaticamente ou requisitar um projeto relacionado ao tópico.
*   **UAT-02**: A API responde perfeitamente em formato JSON estruturado e armazena os registros localmente no SQLite.
*   **UAT-03**: Ao submeter um projeto concluído, ele sai instantaneamente do estado ativo e é renderizado como um novo bloco na galeria de Portfólio.
