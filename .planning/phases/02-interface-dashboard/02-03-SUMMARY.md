---
phase: 02
plan: 03
subsystem: frontend
tags:
  - roadmap
  - semesters
  - curriculum
  - progress
requirements:
  - ROAD-01
  - ROAD-02
---

# Phase 2 Plan 03: Semester Roadmap View Summary

**Duration:** 30 min
**Completed:** 2026-05-26T19:40:00Z

Implementou a árvore de visualização interativa do Roadmap Acadêmico, detalhando os 4 semestres curriculares da ADSU e cruzando o histórico do aluno para calcular e exibir o progresso por bloco.

## What was built

- **Estrutura Curricular em Semestres (`app/static/index.html`):** Criada a divisão visual dos 4 semestres, detalhando módulos (Fundamentos, Engenharia de Dados, Ciência de Dados, Engenharia de IA).
- **Linha do Tempo e Efeitos Visuais (`app/static/css/styles.css`):** Implementada a linha de conexão vertical (Timeline) neon pontilhada ligando os nós curriculares, com estilos diferenciados de status (Módulo Concluído com borda verde/ícone, Módulo Ativo Sugerido com borda azul brilhante, Módulos Bloqueados/Futuros em tons cinzas desbotados).
- **Computação Dinâmica de Completude (`app/static/js/app.js`):** Cruzamento da listagem de aulas concluídas encontradas no ChromaDB com a árvore curricular, gerando o indicador de porcentagem do Semestre 1 na tela.

## Next steps

Implementar o Console do Mentor IA com streaming SSE em tempo real, Marked e Highlight.js (Plan 04).
