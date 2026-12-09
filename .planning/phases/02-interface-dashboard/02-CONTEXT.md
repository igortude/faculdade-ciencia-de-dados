# Phase 2: Interface & Dashboard - Context

**Gathered:** 2026-05-26
**Status:** Ready for planning
**Source:** YOLO Direct Flow

<domain>
## Phase Boundary

O objetivo desta fase é construir o frontend da plataforma ADSU como uma Single Page Application (SPA) responsiva e elegante usando HTML5, CSS3 baunilha (curado e harmônico) e JavaScript puro. A interface se comunicará com o backend FastAPI criado na Fase 1.

Entregáveis:
- Sistema SPA com sidebar de navegação dinâmica (7 seções: Dashboard, Aulas, Exercícios, Revisões, Projetos, Roadmap, Mentor IA).
- Tela de Dashboard com widgets de progresso dinâmicos (progresso do semestre, aulas concluídas, revisões pendentes, etc.).
- Tela de Visualização do Roadmap com progresso interativo por semestre e módulos.
- Área de chat integrada com o Mentor com suporte a Markdown, syntax highlighting de código e exibição progressiva (streaming) em tempo real.
- Interface responsiva com design premium, transições suaves, tipografia refinada (Google Fonts / Inter) e paleta de cores harmoniosa HSL (Dark Mode moderno com acentos de brilho azul/violeta).

</domain>

<decisions>
## Implementation Decisions

### 1. Stack e Arquitetura Frontend
- Vanilla HTML5 + CSS3 + Modern ES6+ JavaScript. Sem frameworks como React/Vue/Tailwind para máxima velocidade de carregamento local, controle total e fidelidade às diretrizes do projeto.
- Roteamento do tipo SPA (Single Page Application) simples, controlando a visibilidade de seções (`<section class="page-view">`) via JS, evitando reloads de página inteira.

### 2. Design System & Aesthetics (Premium Dark Mode)
- **Tipografia:** Fonte do Google: `Inter` para legibilidade premium e `Outfit` para cabeçalhos.
- **Paleta de Cores (Harmonious HSL):**
  - Background base: HSL ultra-dark escuro e elegante (ex: `hsl(224, 71%, 4%)`).
  - Cores secundárias/panels: HSL glassmorphism translúcido suave (ex: `hsl(222, 47%, 11%, 0.5)` com blur).
  - Acentos principais: HSL vibrantes de azul elétrico (`hsl(217, 91%, 60%)`) e violeta futurista (`hsl(263, 90%, 65%)`).
- **Animações:** Hover states responsivos com `transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1)`, gradientes sutis animados e micro-transições de fade-in para carregamento de abas.

### 3. Tela 1 — Layout Sidebar Navegável (UI-01, UI-03)
- Sidebar vertical persistente com navegação fluida pelos 7 módulos definidos no requisito `UI-01`.
- Sidebar retrátil para telas menores (responsividade total `UI-03`).

### 4. Tela 2 — Dashboard de Progresso (UI-02)
- Exibição dinâmica das métricas:
  - Progresso do semestre atual (%) calculado em tempo real a partir de dados reais do ChromaDB.
  - Aulas concluídas e sugeridas.
  - Badge de revisões pendentes carregadas do ChromaDB.

### 5. Tela 3 — Visualização do Roadmap por Semestres (ROAD-01, ROAD-02)
- Renderização visual interativa dos 4 semestres e seus módulos curriculares associados.
- Checkboxes/indicadores visuais de completude para cada módulo baseados nos dados das aulas finalizadas.

### 6. Tela 4 — Chat com o Mentor (UI-04)
- Área de chat com campo de input persistente.
- Renderização rica de mensagens em Markdown usando uma biblioteca leve como `marked.js` carregada via CDN local (ou implementada de forma limpa).
- Blocos de código com destaque sintático elegante (Syntax Highlight) usando `highlight.js` carregado via CDN.
- Suporte a consumo nativo do streaming SSE (`/api/chat`) atualizando o DOM dinamicamente token por token.

### 7. Integração e Comunicação com o Backend
- O frontend consome diretamente `/api/models` no carregamento para listar modelos, `/health` para status do sistema e envia mensagens via POST `/api/chat` para obter a resposta streamada.

### the agent's Discretion
- Detalhes visuais dos cards do dashboard.
- Escolha da biblioteca Markdown (Marked.js foi escolhida pela leveza e compatibilidade).
- Efeitos visuais adicionais como glow de bordas e gradients nas caixas dos widgets.

</decisions>

<canonical_refs>
## Canonical References

### Requisitos e Roadmap
- `.planning/REQUIREMENTS.md` — Requisitos UI-01 a UI-05 e ROAD-01 a ROAD-02.
- `.planning/ROADMAP.md` — Objetivos e planos da Fase 2.
- `.planning/STATE.md` — Estado do progresso atual.

### Backend Integrado
- `app/routers/chat.py` — POST `/api/chat` (streaming SSE).
- `app/routers/models.py` — GET `/api/models`.
- `main.py` — Inicia FastAPI com health check.

</canonical_refs>

<specifics>
## Specific Ideas

- Usar `backdrop-filter: blur(12px)` para criar painéis modernos com efeito de vidro (glassmorphism).
- Usar gradientes lineares diagonais (`linear-gradient(135deg, var(--accent-blue), var(--accent-violet))`) nos cards do dashboard para dar a sensação de sofisticação.
- O scroll da tela de chat deve rolar suavemente para o fundo (`scroll-behavior: smooth`) conforme novos tokens de streaming chegam.

</specifics>

<deferred>
## Deferred Ideas

- Sistema de exercícios interativos e quizzes (Fase 3: Mentor & Ensino).
- Histórico completo interativo e pesquisa com Tavily (Fase 4: Memória & Pesquisa).
- Agendador FSRS e interface de quiz activa (Fase 5: Revisão Espaçada).
- Projetos práticos e portfólio (Fase 6).

</deferred>

---

*Phase: 02-interface-dashboard*
*Context gathered: 2026-05-26 via YOLO Direct Flow*
