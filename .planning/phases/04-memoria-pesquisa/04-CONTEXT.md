# Phase 04: Memória & Pesquisa - Context

**Gathered:** 2026-05-27
**Status:** Ready for planning
**Source:** Manual Design Ingest

<domain>
## Phase Boundary

Esta fase implementa a camada de persistência e pesquisa inteligente (RAG) da ADSU. O objetivo é fazer com que o sistema se lembre de tudo que o aluno estudou, das aulas que concluiu e das suas dificuldades, além de permitir pesquisa web para termos e tecnologias recentes através da API Tavily.

### Entregáveis da Fase:
1. **ChromaDB Integrado**: Serviços de armazenamento e busca semântica para aulas e histórico de chat.
2. **Histórico e Progresso Persistentes**: Salvar o estado do roadmap, aulas concluídas e progresso do semestre em banco SQLite ou JSON local.
3. **Agente de Pesquisa Web**: Serviço conectado à Tavily API para recuperar documentações e exemplos de código atualizados.
4. **Dashboard com Analytics Reais**: Dashboard alimentado por dados reais de progresso e histórico.
5. **RAG no Mentor**: Injeção automática de notas de aulas relevantes e histórico de conversa antes do LLM responder ao aluno.

</domain>

<decisions>
## Implementation Decisions

### 1. Vector Store (ChromaDB)
- **Engine**: ChromaDB persistente local (`./data/chroma`).
- **Embeddings**: Usar a biblioteca padrão do ChromaDB (`SentenceTransformerEmbeddingFunction`) para embeddings locais e offline de alta performance.
- **Coleções**:
  - `lessons`: Armazena partes das aulas geradas, permitindo recuperar explicações passadas. Metadados: `semester`, `module`, `topic`, `section_title`.
  - `chat_memory`: Armazena mensagens trocadas no chat do Mentor. Metadados: `semester`, `timestamp`, `role`.
  - `student_difficulties`: Armazena tópicos e exercícios onde o aluno teve dificuldade (erros e dicas). Metadados: `topic`, `exercise_id`, `attempts`.

### 2. Progresso do Aluno & Analytics
- **Tecnologia**: SQLite (`./data/adsu.db`) para tabelas relacionais simples de progresso:
  - `completed_lessons`: `(topic_id, completed_at, score)`
  - `student_profile`: `(key, value)` - para guardar preferências de estudo e streak.
- **Integração com Frontend**: Endpoints no FastAPI para recuperar o progresso real no Dashboard e atualizar o Roadmap (cards verdes para concluído, amarelo em progresso).

### 3. Agente de Pesquisa (Tavily)
- **API**: Tavily Python SDK ou chamadas HTTP diretas usando `TAVILY_API_KEY` do arquivo `.env`.
- **Fallback**: Se a chave de API não estiver no `.env` ou ocorrer falha de rede, fazer fallback silencioso avisando no console e retornando resultados vazios sem quebrar a aplicação.
- **Trigger de Pesquisa**: O Mentor ativa a pesquisa dinamicamente quando a pergunta do usuário demandar informações sobre APIs atualizadas, bugs específicos, ou quando o prompt indicar intenção de busca.

### 4. RAG no Mentor Chat
- Antes de cada resposta no chat, o Mentor busca no ChromaDB os blocos de aulas relevantes à pergunta do aluno.
- As informações recuperadas são adicionadas como um bloco de contexto no prompt do LLM: `**Notas de Aula Relevantes:** [conteúdo]`.

</decisions>

<canonical_refs>
## Canonical References

### Backend / Config
- `app/config.py` — Configurações globais e portas
- `app/services/ollama_service.py` — Comunicação com Ollama
- `app/services/mentor_service.py` — Regras do Mentor e routing

### Frontend / UI
- `app/static/js/app.js` — Gerenciador de estado SPA
- `app/static/index.html` — Layout do Dashboard e Roadmap

</canonical_refs>

<specifics>
## Specific Ideas
- Usar SQLite para metadados relacionais e ChromaDB apenas para busca semântica de textos, evitando sobrecarregar o ChromaDB com dados tabulares de progresso.
- Criar a pasta `./data` automaticamente no bootstrap da aplicação caso ela não exista.

</specifics>

<deferred>
## Deferred Ideas
- Multi-usuário (fora de escopo do projeto ADSU v1).
- Cloud deploy do banco de dados (banco local é o padrão).

</deferred>

---

*Phase: 04-memoria-pesquisa*
*Context gathered: 2026-05-27*
