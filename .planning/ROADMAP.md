# ROADMAP: ADSU — Alternative Data Science University

**Projeto:** Alternative Data Science University (ADSU)
**Milestone:** v1.0 — Plataforma Educacional Local
**Granularidade:** Standard (5–8 fases, 3–5 planos cada)
**Modo:** Vertical MVP

---

## Visão Geral

| # | Fase | Goal | Requirements | Critérios |
|---|------|------|--------------|-----------|
| 1 | Foundation Setup | 3/3 | Complete   | 2026-05-26 |
| 2 | Interface & Dashboard | 4/4 | Complete   | 2026-05-26 |
| 3 | Mentor & Ensino | Aulas geradas + exercícios pelo Mentor | TEACH-01..05, EX-01..04 | 5 |
| 4 | Memória & Pesquisa | Progresso persistido + Tavily integrado | MEM-01..04, SRCH-01..02, ROAD-03 | 4 |
| 5 | Revisão Espaçada | FSRS + revisões agendadas e dashboard | REV-01..04, ROAD-04 | 4 |
| 6 | Projetos & Portfolio | Agente de projetos + registro de portfólio | PROJ-01..03 | 3 |

---

### Phase 1: Foundation Setup

**Goal:** Sistema inicia, conecta ao Ollama local, ChromaDB pronto e respostas streamadas funcionando — base técnica sólida antes de qualquer UI
**Mode:** mvp

**Requirements:**
- INFRA-01, INFRA-02, INFRA-03, INFRA-04, INFRA-05

**Success Criteria:**
1. `python main.py` inicia o servidor FastAPI e abre `http://localhost:8000` sem erros
2. Endpoint `/api/models` retorna lista de modelos Ollama disponíveis incluindo `qwen3:8b`
3. Endpoint `/api/chat` recebe mensagem e retorna resposta streamada do `qwen3:8b` token a token
4. ChromaDB inicializa coleção local em `./data/chroma` sem erros na primeira execução

**Plans:**
- `PLAN-01-backend-fastapi.md` — Estrutura do projeto, rotas FastAPI, integração Ollama com streaming
- `PLAN-02-chromadb-setup.md` — Inicialização ChromaDB, coleções, helper de persistência
- `PLAN-03-config-e2e-test.md` — Config do projeto (env, modelos padrão), teste end-to-end da stack

---

### Phase 2: Interface & Dashboard

**Goal:** Interface web visual com sidebar navegável, dashboard de progresso e visualização do roadmap por semestres
**Mode:** mvp
**UI hint**: yes

**Requirements:**
- UI-01, UI-02, UI-03, UI-04, UI-05, ROAD-01, ROAD-02

**Success Criteria:**
1. Sidebar com 7 seções está visível e navegável; clicar em cada item carrega a tela correspondente sem reload de página
2. Dashboard exibe: aula atual, progresso do semestre em %, conceitos dominados (placeholder), revisões pendentes (0) e próxima aula sugerida
3. Tela de Roadmap exibe os 4 semestres com módulos e % de progresso (iniciando em 0%)
4. Área de chat com Mentor renderiza markdown e blocos de código com syntax highlight

**Plans:**
- `PLAN-01-layout-sidebar.md` — HTML/CSS base, sidebar, sistema de navegação SPA simples
- `PLAN-02-dashboard-ui.md` — Dashboard com widgets de progresso, cards de status, integração com API
- `PLAN-03-roadmap-view.md` — Visualização dos 4 semestres, módulos, indicadores de progresso
- `PLAN-04-chat-interface.md` — Área de chat com Mentor, streaming, renderização de markdown/código

---

### Phase 3: Mentor & Ensino

**Goal:** Aluno pode iniciar uma aula, receber conteúdo estruturado completo do Mentor e praticar com exercícios
**Mode:** mvp

**Requirements:**
- TEACH-01, TEACH-02, TEACH-03, TEACH-04, TEACH-05, EX-01, EX-02, EX-03, EX-04

**Success Criteria:**
1. Aluno clica em uma aula do roadmap e o Mentor gera o conteúdo completo (9 seções do formato padrão) em menos de 60 segundos
2. O especialista técnico `deepseek-coder:6.7b` é acionado automaticamente quando a aula envolve código Python e a resposta contém código executável comentado
3. Cada aula gerada contém pelo menos 1 exercício guiado (com dicas) e 1 exercício independente
4. Quando aluno submete resposta errada no exercício, Mentor explica o erro com analogia e mostra raciocínio correto
5. Aluno pode pedir dica no exercício e recebe orientação parcial (não a resposta completa)

**Plans:**
- `PLAN-01-mentor-agent.md` — System prompt do Mentor, roteamento qwen3:8b/deepseek-coder, lógica de seleção de modelo
- `PLAN-02-lesson-generator.md` — Gerador de aulas estruturadas (9 seções), templates de prompt por tipo de conteúdo
- `PLAN-03-exercise-system.md` — Gerador de exercícios progressivos, validação de resposta, feedback de erro, sistema de dicas
- `PLAN-04-lesson-viewer.md` — Tela de aula no frontend: exibição das 9 seções, navegação entre partes, área de exercício

---

### Phase 4: Memória & Pesquisa

**Goal:** Sistema lembra o que o aluno estudou, personaliza respostas com base no histórico e usa Tavily para embasar conteúdo técnico
**Mode:** mvp

**Requirements:**
- MEM-01, MEM-02, MEM-03, MEM-04, SRCH-01, SRCH-02, ROAD-03

**Success Criteria:**
1. Ao iniciar sessão, Mentor carrega últimas 5 aulas estudadas e menciona o contexto na primeira resposta sem que o aluno precise explicar onde parou
2. Tópicos onde o aluno errou exercícios ficam marcados como "dificuldade" no ChromaDB e o Mentor os reforça nas próximas aulas relacionadas
3. Tela "Histórico" exibe lista de aulas concluídas com data, tópico e % de acerto nos exercícios
4. Quando Mentor responde questão técnica, busca no Tavily documentação relevante e cita a fonte na resposta

**Plans:**
- `PLAN-01-memory-chromadb.md` — Schema ChromaDB para progresso, dificuldades e histórico; funções de leitura/escrita
- `PLAN-02-session-context.md` — Carregamento de contexto do aluno no início da sessão, injeção no system prompt do Mentor
- `PLAN-03-tavily-research.md` — Integração Tavily API, trigger automático para questões técnicas, injeção de contexto na resposta
- `PLAN-04-next-lesson-engine.md` — Motor de sugestão de próxima aula com base em progresso e lacunas detectadas

---

### Phase 5: Revisão Espaçada

**Goal:** Todo conteúdo aprendido gera revisões automáticas agendadas usando FSRS; aluno faz revisões pelo sistema e vê pendências no dashboard
**Mode:** mvp

**Requirements:**
- REV-01, REV-02, REV-03, REV-04, ROAD-04

**Success Criteria:**
1. Ao concluir uma aula, sistema registra automaticamente 5 revisões agendadas (1, 3, 7, 15, 30 dias) no ChromaDB
2. Dashboard mostra badge com número de revisões pendentes hoje; badge atualiza em tempo real
3. Aluno acessa tela de Revisões, vê os conceitos pendentes e realiza quiz gerado pelo Mentor
4. Após cada revisão, FSRS calcula a próxima data com base na qualidade (0–5) e atualiza o agendamento

**Plans:**
- `PLAN-01-fsrs-integration.md` — Instalação `py-fsrs`, schema de cards/revisões no ChromaDB, cálculo de próxima data
- `PLAN-02-revision-scheduler.md` — Trigger de criação de revisões ao concluir aula, hook no sistema de memória
- `PLAN-03-quiz-generator.md` — Gerador de quiz por Mentor baseado no conteúdo original da aula, avaliação de qualidade de resposta
- `PLAN-04-revision-ui.md` — Tela de Revisões, fila de pendentes, interface de quiz, feedback pós-revisão e atualização do dashboard

---

### Phase 6: Projetos & Portfolio

**Goal:** Ao concluir um módulo, aluno recebe sugestão de mini-projeto aplicado; pode registrar conclusão e ver portfolio interno
**Mode:** mvp

**Requirements:**
- PROJ-01, PROJ-02, PROJ-03

**Success Criteria:**
1. Ao marcar um módulo como concluído, Agente de Projetos sugere automaticamente 1 mini-projeto com descrição, objetivos e critérios de conclusão
2. Mini-projeto inclui dicas de implementação e sugere dataset real quando aplicável
3. Aluno pode marcar projeto como concluído e adicionar notas; projeto aparece na tela de Portfólio com data e tópico

**Plans:**
- `PLAN-01-project-agent.md` — Agente de Projetos: prompt para geração de mini-projetos contextualizados ao módulo concluído
- `PLAN-02-project-ui.md` — Tela de Projetos: sugestão ativa, detalhes do projeto, critérios de conclusão
- `PLAN-03-portfolio.md` — Registro de conclusão, tela de Portfolio com histórico de projetos, notas do aluno

---

## Backlog (pós-v1)

- Skills modulares plugáveis (Pandas, SQL, ML, Statistics, Visualization, Debug, Career)
- Prompts otimizados para NotebookLM (roteiros de aula e podcast)
- Quizzes visuais com múltipla escolha
- Streak de estudos e metas semanais
- Analytics de progresso (gráficos, relatório semanal)
- Personalização de ritmo por tempo disponível por dia
