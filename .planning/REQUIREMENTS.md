# Requirements: ADSU — Alternative Data Science University

**Definido:** 2026-05-26
**Core Value:** O aluno sente que tem um professor particular de Data Science disponível 24h, que sabe exatamente onde ele está, o que ele já aprendeu, e o que ele precisa estudar hoje.

## v1 Requirements

### Infraestrutura

- [x] **INFRA-01**: Sistema inicia com `python main.py` (ou equivalente) e abre interface web no browser
- [x] **INFRA-02**: Backend FastAPI conecta ao Ollama local na porta 11434 e lista modelos disponíveis
- [x] **INFRA-03**: Sistema detecta automaticamente os modelos Ollama instalados e usa `qwen3:8b` como mentor padrão
- [x] **INFRA-04**: ChromaDB é inicializado localmente para persistência de memória e histórico
- [x] **INFRA-05**: Respostas do LLM são streamadas token a token para a interface (sem esperar resposta completa)

### Interface

- [x] **UI-01**: Interface web exibe sidebar com navegação: Dashboard, Aulas, Exercícios, Revisões, Projetos, Roadmap, Mentor IA
- [x] **UI-02**: Dashboard mostra: aula atual, progresso do semestre (%), conceitos dominados, revisões pendentes e próxima aula sugerida
- [x] **UI-03**: Todas as telas são responsivas e funcionam no browser sem instalação de extensões
- [x] **UI-04**: Área de chat com o Mentor IA renderiza markdown, blocos de código com syntax highlight e output esperado
- [x] **UI-05**: Tela de Aula exibe estrutura completa: Objetivo, Conceito, Explicação técnica, Código, Exercício guiado, Revisão, Próximo passo

### Ensino e Mentor

- [ ] **TEACH-01**: Aluno pode iniciar uma nova aula a partir do roadmap e o Mentor gera o conteúdo estruturado completo
- [ ] **TEACH-02**: Cada aula gerada segue o formato padrão: Objetivo → Conceito intuitivo → Explicação técnica → Código comentado → Output esperado → Exercício guiado → Exercício independente → Revisão → Próximo passo
- [ ] **TEACH-03**: O Mentor responde dúvidas do aluno no contexto da aula atual com linguagem acessível e analogias
- [ ] **TEACH-04**: O especialista técnico (`deepseek-coder:6.7b`) é acionado automaticamente para questões de código e debugging
- [ ] **TEACH-05**: O sistema não presume conhecimento prévio — explica termos técnicos antes de usá-los

### Memória e Progresso

- [ ] **MEM-01**: Sistema armazena automaticamente quais aulas foram concluídas e em que data
- [ ] **MEM-02**: Sistema armazena dificuldades relatadas pelo aluno (tópicos onde errou exercícios ou pediu mais explicação)
- [ ] **MEM-03**: O Mentor carrega o histórico do aluno antes de cada sessão e personaliza a resposta com base no progresso
- [ ] **MEM-04**: Aluno pode ver seu histórico de aulas concluídas e tópicos estudados

### Roadmap Adaptativo

- [x] **ROAD-01**: Sistema exibe roadmap completo em 4 semestres: Fundamentos → Dados → Ciência de Dados → Projetos Reais
- [x] **ROAD-02**: Roadmap mostra posição atual do aluno e % de completude por semestre
- [ ] **ROAD-03**: Sistema sugere automaticamente qual aula o aluno deve estudar a seguir com base no progresso
- [ ] **ROAD-04**: Agente Roadmap detecta lacunas (tópicos pulados ou com muitas dificuldades) e reorganiza prioridades

### Exercícios

- [ ] **EX-01**: Cada aula gera pelo menos 1 exercício guiado (passo a passo) e 1 exercício independente
- [ ] **EX-02**: Exercícios começam simples e aumentam progressivamente de dificuldade dentro do módulo
- [ ] **EX-03**: Quando o aluno submete uma resposta incorreta, o sistema explica o erro e ensina o raciocínio correto
- [ ] **EX-04**: Aluno pode pedir dica sem ver a resposta completa

### Revisão Espaçada

- [ ] **REV-01**: Cada conceito aprendido gera automaticamente revisões agendadas nos intervalos: 1, 3, 7, 15 e 30 dias
- [ ] **REV-02**: Dashboard mostra quantas revisões estão pendentes hoje
- [ ] **REV-03**: Aluno pode realizar revisão pelo sistema (quiz gerado pelo Mentor com base no conteúdo original)
- [ ] **REV-04**: Sistema usa algoritmo FSRS (`py-fsrs`) para calcular próxima data de revisão com base na qualidade da resposta

### Projetos

- [ ] **PROJ-01**: Ao concluir um módulo, o Agente de Projetos sugere 1 mini-projeto aplicado ao conteúdo estudado
- [ ] **PROJ-02**: Projetos têm descrição, objetivos claros, dicas de implementação e critérios de conclusão
- [ ] **PROJ-03**: Aluno pode registrar projeto como concluído e adicioná-lo ao portfólio interno

### Pesquisa Web

- [ ] **SRCH-01**: Agente de Research usa Tavily API para buscar documentação oficial e exemplos atualizados quando solicitado
- [ ] **SRCH-02**: Resultados de pesquisa são injetados no contexto do Mentor antes de responder perguntas técnicas

---

## v2 Requirements

### Multimodalidade

- **MULTI-01**: Sistema gera prompts otimizados para NotebookLM (texto de aula, roteiro de podcast)
- **MULTI-02**: Interface exibe mapas mentais dos módulos estudados
- **MULTI-03**: Quizzes visuais com múltipla escolha além de exercícios abertos

### Skills Modulares

- **SKILL-01**: Arquitetura de Skills plugáveis — cada skill é um agente especializado carregado sob demanda
- **SKILL-02**: Skills iniciais: Python Mentor, Pandas, SQL, Statistics, ML, Data Visualization, Debug, Career

### Personalização Avançada

- **PERS-01**: Aluno configura tempo disponível por dia e o sistema adapta o ritmo
- **PERS-02**: Sistema detecta automaticamente padrões de dificuldade e ajusta profundidade das explicações
- **PERS-03**: Streak de estudos e metas semanais com acompanhamento visual

### Analytics

- **ANAL-01**: Gráfico de progresso ao longo do tempo (horas estudadas, aulas concluídas, acurácia em exercícios)
- **ANAL-02**: Relatório semanal automático de evolução

---

## Out of Scope

| Feature | Motivo |
|---------|--------|
| Suporte multi-usuário | Projeto pessoal; adicionar autenticação aumentaria complexidade sem benefício |
| Deploy em cloud | Foco em uso local com Ollama; custo e complexidade desnecessários |
| Integração direta com NotebookLM API | API não existe publicamente; sistema gera prompts para uso manual |
| Gamificação com ranking/pontos | Fora do objetivo de aprendizado sério; pode virar incentivo errado |
| App mobile | Web-first; mobile é complexidade desnecessária para uso pessoal |
| Suporte a LLMs externos (OpenAI, Anthropic) | Ollama local é suficiente e gratuito; manter privacidade e custo zero |

---

## Traceability

| Requirement | Fase | Status |
|-------------|------|--------|
| INFRA-01 | Fase 1 | Complete |
| INFRA-02 | Fase 1 | Complete |
| INFRA-03 | Fase 1 | Complete |
| INFRA-04 | Fase 1 | Complete |
| INFRA-05 | Fase 1 | Complete |
| UI-01 | Fase 2 | Complete |
| UI-02 | Fase 2 | Complete |
| UI-03 | Fase 2 | Complete |
| UI-04 | Fase 2 | Complete |
| UI-05 | Fase 2 | Complete |
| TEACH-01 | Fase 3 | Pending |
| TEACH-02 | Fase 3 | Pending |
| TEACH-03 | Fase 3 | Pending |
| TEACH-04 | Fase 3 | Pending |
| TEACH-05 | Fase 3 | Pending |
| MEM-01 | Fase 4 | Pending |
| MEM-02 | Fase 4 | Pending |
| MEM-03 | Fase 4 | Pending |
| MEM-04 | Fase 4 | Pending |
| ROAD-01 | Fase 2 | Complete |
| ROAD-02 | Fase 2 | Complete |
| ROAD-03 | Fase 4 | Pending |
| ROAD-04 | Fase 5 | Pending |
| EX-01 | Fase 3 | Pending |
| EX-02 | Fase 3 | Pending |
| EX-03 | Fase 3 | Pending |
| EX-04 | Fase 3 | Pending |
| REV-01 | Fase 5 | Pending |
| REV-02 | Fase 5 | Pending |
| REV-03 | Fase 5 | Pending |
| REV-04 | Fase 5 | Pending |
| PROJ-01 | Fase 6 | Pending |
| PROJ-02 | Fase 6 | Pending |
| PROJ-03 | Fase 6 | Pending |
| SRCH-01 | Fase 4 | Pending |
| SRCH-02 | Fase 4 | Pending |

**Coverage:**
- v1 requirements: 36 total
- Mapeados para fases: 36
- Não mapeados: 0 ✓

---
*Requirements definidos: 2026-05-26*
*Last updated: 2026-05-26 após definição inicial*
