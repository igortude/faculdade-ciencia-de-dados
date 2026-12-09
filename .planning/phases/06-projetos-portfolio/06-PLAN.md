# 06-PLAN.md — Cronograma de Execução da Fase 6

## Fase 6: Projetos & Portfolio

Este plano detalha o cronograma em 4 ondas sucessivas para implementar o motor autônomo de mini-projetos aplicados e a galeria de portfólio no ADSU.

---

## Ondas de Desenvolvimento

### 🌊 Onda 1: Infraestrutura de Dados & Agente LLM (PLAN-01)
*   **Objetivo**: Banco de dados SQLite preparado e gerador LLM estruturado funcional.
*   **Tarefas**:
    1.  Modificar `init_db` em `app/services/database.py` para criar a tabela `projects`.
    2.  Implementar helpers CRUD (`save_project`, `get_active_project`, `get_portfolio_projects`, `complete_project_db`) em `database.py`.
    3.  Implementar `app/services/project_service.py` usando `qwen3:8b` e formato estruturado JSON com fallback instantâneo de alta qualidade.
*   **UAT**:
    -   Tabela de projetos inicializa corretamente sem conflitos.
    -   Serviço extrai e formata projetos didáticos a partir do tópico e conteúdo de aula.

### 🌊 Onda 2: API Endpoints (PLAN-02)
*   **Objetivo**: Criar rotas FastAPI integradas e testadas.
*   **Tarefas**:
    1.  Criar o arquivo `app/routers/projects.py`.
    2.  Implementar endpoints `/projects/suggested/{topic_id}`, `/projects/active`, `/projects/portfolio`, `/projects/complete`.
    3.  Registrar o router no `main.py` e expandir o `/health` check se necessário.
*   **UAT**:
    -   Rotas HTTP respondem com status codes adequados e serialização impecável.

### 🌊 Onda 3: Interface do Usuário Premium (PLAN-03)
*   **Objetivo**: Painel interativo de projetos e galeria de portfólio.
*   **Tarefas**:
    1.  Substituir o placeholder "coming-soon" da página de projetos no `index.html`.
    2.  Adicionar estrutura HTML de card ativo de projeto (com checklist, tips e dataset) e painel grid de portfólio do estudante.
    3.  Estilizar em `styles.css` com cartões de vidro, gradientes ciano/roxo, checklists animados e galeria responsiva.
    4.  Escrever a classe `ProjectManager` em `app.js` controlando as requisições, abas (Sugestão vs Portfólio) e modais/forms de entrega.
*   **UAT**:
    -   Estilo 100% responsivo e elegante.
    -   Interações fluidas com abas e formulários.

### 🌊 Onda 4: Testes de Integração & Homologação (PLAN-04)
*   **Objetivo**: Validar 100% dos fluxos técnicos e de negócio.
*   **Tarefas**:
    1.  Escrever a suíte de testes `test_phase6.py`.
    2.  Executar os testes em ambiente isolado garantindo 100% de passes.
    3.  Atualizar o `STATE.md` para finalizado.
*   **UAT**:
    -   Testes unitários cobrem criação, listagem, recálculos e completude de projetos de ponta a ponta.
