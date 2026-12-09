# PLAN-05: Revisão Espaçada (py-fsrs)

Este plano divide o desenvolvimento da **Fase 5** em 4 entregas atômicas e sequenciais (Ondas).

---

## 🌊 Divisão de Ondas de Trabalho

```mermaid
graph TD
    W1[Onda 1: DB & FSRS Core] --> W2[Onda 2: Quiz Generator]
    W2 --> W3[Onda 3: FastAPI Endpoints]
    W3 --> W4[Onda 4: UI & 3D Carrossel]
```

### Onda 1: FSRS & SQLite Schema (PLAN-01)
*   **Ações**:
    *   Criar a tabela `flashcards` em `app/services/database.py`.
    *   Implementar métodos de CRUD para flashcards (`save_flashcard`, `get_pending_flashcards`, `update_fsrs_card`).
    *   Criar testes unitários para verificação do scheduler da biblioteca `fsrs`.
*   **Ficheiros**: `app/services/database.py`

### Onda 2: Quiz Generator & Hooks de Aula (PLAN-02)
*   **Ações**:
    *   Criar serviço `app/services/quiz_service.py` que recebe markdown de aula e pede ao `qwen3:8b` para extrair 2 a 3 perguntas conceituais.
    *   Adicionar hook em `app/routers/lessons.py` para gerar os cards automaticamente quando a aula é concluída.
*   **Ficheiros**: `app/services/quiz_service.py`, `app/routers/lessons.py`

### Onda 3: FastAPI Endpoints & Health Check Update (PLAN-03)
*   **Ações**:
    *   Criar o router `app/routers/reviews.py` contendo:
        *   `GET /api/reviews/pending`
        *   `POST /api/reviews/submit`
        *   `POST /api/reviews/generate-for-lesson`
    *   Atualizar o endpoint `/health` em `main.py` para retornar o número total de revisões pendentes no dia.
*   **Ficheiros**: `app/routers/reviews.py`, `main.py`

### Onda 4: UI & Carrossel 3D Flip Flashcard (PLAN-04)
*   **Ações**:
    *   Desenhar tela de Revisões no `index.html`.
    *   Estilizar cartões holográficos de vidro 3D em `styles.css` com efeito de flip horizontal.
    *   Implementar interatividade no `app.js` (carregar cards, revelar resposta, dar rating FSRS, e notificar ao terminar).
*   **Ficheiros**: `app/static/index.html`, `app/static/js/app.js`, `app/static/css/styles.css`

---

## 📈 Critérios de Validação da Fase
*   `pytest test_phase5.py` passa 100% de ponta a ponta.
*   Interação visual testada no navegador sem vazamento de layout.
