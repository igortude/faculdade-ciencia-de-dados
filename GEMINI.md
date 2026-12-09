# ADSU — Alternative Data Science University

## Guia de Trabalho GSD

Este arquivo orienta o agente de IA sobre como trabalhar neste projeto.

## Contexto do Projeto

- **Tipo:** Aplicação educacional local — FastAPI backend + HTML/CSS/JS frontend + Ollama LLM
- **Objetivo:** Plataforma de aprendizado pessoal de Ciência de Dados guiada por IA
- **Arquivos de planejamento:** `.planning/` — PROJECT.md, ROADMAP.md, REQUIREMENTS.md, STATE.md

## Fluxo de Trabalho GSD

1. Consultar `.planning/STATE.md` para entender a fase atual
2. Consultar `.planning/ROADMAP.md` para os planos da fase
3. Executar os planos da fase em paralelo quando possível
4. Commitar artefatos atomicamente após cada entrega
5. Atualizar STATE.md ao concluir a fase

## Próximo Passo

**Fase 1: Foundation Setup**
- Goal: Backend FastAPI + Ollama + ChromaDB funcionando com streaming
- Requirements: INFRA-01 a INFRA-05

Iniciar com: `/gsd-discuss-phase 1` ou `/gsd-plan-phase 1`

## Stack Técnica

- **Backend:** Python 3.11+ / FastAPI
- **LLM Runtime:** Ollama local (porta 11434)
- **Modelo Mentor:** qwen3:8b
- **Modelo Técnico:** deepseek-coder:6.7b-instruct-q4_K_M
- **Memória:** ChromaDB (local, `./data/chroma`)
- **Revisão espaçada:** py-fsrs (FSRS algorithm)
- **Pesquisa web:** Tavily API
- **Frontend:** HTML / CSS / JavaScript (SPA simples, sem framework)
- **Streaming:** FastAPI StreamingResponse + EventSource no frontend

## Convenções

- Código em Python 3.11+, tipado com type hints
- Variáveis de ambiente em `.env` (não commitar)
- Chave Tavily em `.env` como `TAVILY_API_KEY`
- Dados locais em `./data/` (não commitar)
- Seguir formato de aula: 9 seções obrigatórias (ver REQUIREMENTS.md TEACH-02)
