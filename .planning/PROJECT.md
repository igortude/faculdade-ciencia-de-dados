# ADSU — Alternative Data Science University

## What This Is

Plataforma de aprendizado pessoal guiada por IA que atua como uma universidade particular de Ciência de Dados. O sistema ensina progressivamente do zero, acompanha a evolução do aluno, gera aulas estruturadas, exercícios e revisões espaçadas — substituindo a grade fraca de uma faculdade EAD por um mentor inteligente e adaptativo.

## Core Value

O aluno sente que tem um professor particular de Data Science disponível 24h, que sabe exatamente onde ele está, o que ele já aprendeu, e o que ele precisa estudar hoje.

## Requirements

### Validated

<!-- Nenhum ainda — entregar para validar -->

(None yet — ship to validate)

### Active

- [ ] Mentor de IA que ensina Ciência de Dados progressivamente, do zero ao avançado
- [ ] Roadmap adaptativo organizado em semestres e módulos
- [ ] Aulas estruturadas com introdução, conceito, código comentado, exercício guiado e revisão
- [ ] Sistema de memória (ChromaDB) que armazena progresso, dificuldades e histórico
- [ ] Sistema de revisão espaçada (1, 3, 7, 15, 30 dias) para fixação de conteúdo
- [ ] Sistema multiagente: Mentor, Roadmap, Research, Revision e Project agents
- [ ] Interface web visual com sidebar, dashboard de progresso e navegação por módulos
- [ ] Integração com Tavily API para buscar documentação e exemplos atualizados
- [ ] Geração de exercícios progressivos com explicação de erros
- [ ] Sistema de projetos práticos por módulo para construção de portfólio

### Out of Scope

- Suporte a múltiplos usuários — projeto pessoal, single-user
- Integração direta com NotebookLM — gera prompts, não integra via API
- Deploy em produção/cloud — roda localmente com Ollama
- Gamificação avançada (pontos, rankings) — fora do MVP

## Context

- **Ambiente**: Linux local com Ollama instalado e modelos disponíveis: `qwen3:8b` (mentor principal), `deepseek-coder:6.7b-instruct` (especialista técnico), `qwen2.5:7b`, `llama3.1`, `phi3:mini`
- **Memória/RAG**: ChromaDB para armazenar progresso, revisões e histórico acadêmico
- **Pesquisa web**: Tavily API (`SUA_CHAVE_TAVILY_AQUI`)
- **Perfil do aluno**: definido em app/context/student_profile.md (não versionado)
- **Ponto de partida**: Semestre 1 (Fundamentos) — lógica, Python básico, matemática básica, terminal, Git, pensamento computacional
- **Filosofia**: Ensino lento, progressivo, com analogias, exemplos reais, sem sobrecarga cognitiva

## Constraints

- **Stack**: FastAPI (Python) no backend + HTML/CSS/JS no frontend — escolha por controle total do layout e facilidade de integração com Ollama
- **Modelos**: Ollama local apenas — sem APIs externas de LLM (custo zero, privacidade total)
- **Single-user**: Não há autenticação; sistema para uso exclusivo do desenvolvedor/aluno
- **Offline-first**: Funciona sem internet, exceto pesquisas via Tavily (opcional)

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| FastAPI + HTML/CSS/JS em vez de Streamlit ou Open WebUI | Controle total sobre layout e UX; Streamlit é limitado para dashboard rico com sidebar e múltiplas views | — Pending |
| qwen3:8b como modelo mentor principal | Melhor desempenho em raciocínio e explicação pedagógica dentre os modelos disponíveis | — Pending |
| deepseek-coder:6.7b como especialista técnico | Especializado em código; separa responsabilidades de ensino e geração de código | — Pending |
| ChromaDB para memória/RAG | Leve, local, sem dependência de serviço externo; integração Python nativa | — Pending |
| Sistema multiagente separado por responsabilidade | Cada agente tem papel claro (Mentor, Roadmap, Research, Revision, Project); facilita evolução modular | — Pending |

## Evolution

Este documento evolui a cada transição de fase e milestone.

**Após cada transição de fase** (via `/gsd-transition`):
1. Requirements invalidados? → Mover para Out of Scope com motivo
2. Requirements validados? → Mover para Validated com referência de fase
3. Novos requirements emergiram? → Adicionar em Active
4. Decisões a registrar? → Adicionar em Key Decisions
5. "What This Is" ainda preciso? → Atualizar se driftou

**Após cada milestone** (via `/gsd-complete-milestone`):
1. Revisão completa de todas as seções
2. Verificar Core Value — ainda é a prioridade certa?
3. Auditar Out of Scope — motivos ainda válidos?
4. Atualizar Context com estado atual

---
*Last updated: 2026-05-26 após inicialização*
