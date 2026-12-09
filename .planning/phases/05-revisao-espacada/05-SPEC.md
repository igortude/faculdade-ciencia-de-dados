# SPEC-05: Revisão Espaçada (py-fsrs)

**Milestone:** v1.0 — Plataforma Educacional Local
**Fase:** 5
**Responsável:** Antigravity (AI Architect)
**Status:** Approved

---

## 🎯 Objetivo da Fase
Implementar o algoritmo FSRS (Free Spaced Repetition Scheduler) no backend para gerenciar a memorização de conceitos de Ciência de Dados estudados pelo aluno. Todo conceito aprendido deve gerar revisões automáticas agendadas, que o aluno responde na tela de **Revisões** da UI, retroalimentando o algoritmo para ajustar dinamicamente as próximas datas de repetição baseadas no desempenho individual.

---

## 📋 Requisitos v1 Escopados

| ID | Título | Descrição |
|----|--------|-----------|
| **REV-01** | Agendamento Automático | Cada conceito aprendido gera automaticamente revisões agendadas nos intervalos FSRS. |
| **REV-02** | Contagem no Dashboard | Dashboard mostra o número exato de revisões pendentes hoje com atualização em tempo real. |
| **REV-03** | Interface de Quiz | O aluno realiza sessões de revisão via quiz gerado dinamicamente com base nas notas originais. |
| **REV-04** | Algoritmo py-fsrs | O sistema usa a biblioteca `fsrs` (`py-fsrs`) para recalcular intervalos baseados na avaliação (Again, Hard, Good, Easy). |
| **ROAD-04**| Ajuste de Roadmap | Detecção de lacunas de repetição ou alta taxa de esquecimento retroalimenta a prioridade de recomendação de estudo. |

---

## 🏗️ Arquitetura e Modelagem de Dados

### 1. Banco de Dados SQLite (`app/services/database.py`)
Criaremos a tabela `flashcards` para persistência dos cartões de memória do algoritmo FSRS:

```sql
CREATE TABLE IF NOT EXISTS flashcards (
    card_id INTEGER PRIMARY KEY,           -- ID único gerado pelo FSRS ou gerado no DB
    topic_id TEXT NOT NULL,                 -- ID do tópico da aula correspondente
    concept TEXT NOT NULL,                  -- Nome do conceito ou subseção
    question TEXT NOT NULL,                 -- Pergunta gerada pelo Quiz Generator
    answer TEXT NOT NULL,                   -- Resposta modelo sugerida
    state INTEGER NOT NULL DEFAULT 0,       -- Estado FSRS: New(0), Learning(1), Review(2), Relearning(3)
    step INTEGER NOT NULL DEFAULT 0,        -- Passo no ciclo de aprendizado
    stability REAL,                         -- Estabilidade (FSRS parameter)
    difficulty REAL,                        -- Dificuldade do card (FSRS parameter)
    due TEXT NOT NULL,                      -- Data/Hora UTC da próxima revisão (Formato ISO)
    last_review TEXT                        -- Data/Hora UTC do último estudo
);
```

### 2. Fluxo do Algoritmo FSRS no Backend
Toda conclusão de aula (`POST /api/lesson/complete`) ou erro recorrente de exercício acionará o **Flashcard Generator**:
1. O backend acionará o `qwen3:8b` via prompt estruturado passando o conteúdo da aula para gerar de 2 a 3 flashcards (Pergunta + Resposta) focados nos conceitos fundamentais.
2. Cada flashcard será inicializado como um objeto `Card()` vazio da biblioteca `fsrs`.
3. Os metadados do `Card` serializados via `.to_dict()` e a Pergunta/Resposta serão gravados na tabela `flashcards` do SQLite.

### 3. Sessão de Revisão e Feedback Loop
1. O frontend consome `GET /api/reviews/pending` para carregar cards onde `due <= NOW` (UTC).
2. Na tela de **Revisões**, o card é apresentado com a pergunta. O aluno pode clicar em "Ver Resposta" e comparar a sua resposta intuitiva com a resposta modelo.
3. O aluno escolhe um dos quatro botões FSRS correspondentes à sua facilidade de recordar:
   *   🔴 **Again** (Esqueci completamente - FSRS Rating: Again)
   *   🟡 **Hard** (Lembrei com muita dificuldade - FSRS Rating: Hard)
   *   🟢 **Good** (Lembrei com esforço médio/normal - FSRS Rating: Good)
   *   🔵 **Easy** (Lembrei imediatamente e com clareza - FSRS Rating: Easy)
4. O frontend envia `POST /api/reviews/submit` com `card_id` e o `rating` selecionado (1-4).
5. O backend reconstrói o `Card` com `Card.from_dict(...)`, executa `Scheduler().review_card(card, rating, NOW_UTC)`, grava os novos parâmetros FSRS atualizados no SQLite, e cria uma linha na tabela de logs para histórico acadêmico.

---

## ⚡ Detalhes das APIs do Backend (`app/routers/reviews.py`)

*   **`GET /api/reviews/pending`**:
    *   Retorna a lista de flashcards pendentes cuja data `due` seja menor ou igual ao momento atual (UTC).
*   **`POST /api/reviews/submit`**:
    *   Payload: `{ "card_id": 123, "rating": 3 }` (onde rating é de 1 a 4, representando Rating.Again, Rating.Hard, Rating.Good, Rating.Easy).
    *   Processa e recalcula o agendamento via `fsrs` e salva no SQLite.
*   **`POST /api/reviews/generate-for-lesson`**:
    *   Gera dinamicamente flashcards para uma aula específica utilizando o LLM qwen3:8b com base no Markdown das seções e insere no banco SQLite.

---

## 🖥️ Componentes de UI (Frontend SPA)

*   **Dashboard Widget (Revisões Pendentes)**:
    *   Exibe um indicador circular ou badge ativo contendo a contagem em tempo real de `reviews_pending`. Se houver pendências, o card brilha levemente em gradiente ciano/roxo.
*   **Tela "Revisões" (`page-revisoes` no SPA)**:
    *   *Empty State*: Se a fila estiver vazia: "🎉 Tudo revisado! Seus conceitos estão seguros na memória de longo prazo."
    *   *Card Carousel*: Apresentação interativa de flashcard de vidro tridimensional.
        *   **Face 1 (Pergunta)**: "O que é overfitting e qual o seu impacto em dados de teste?"
        *   **Ação**: Botão "Revelar Resposta" com transição de flip/rotação em CSS 3D.
        *   **Face 2 (Resposta)**: Mostra a resposta modelo estruturada e exibe os 4 botões coloridos de rating FSRS (Again, Hard, Good, Easy) com dica de tempo estimada (ex: "em 10 min", "em 2 dias", "em 4 dias", "em 10 dias").
*   **Streak Toast Celebration**:
    *   Notificação vibrante flutuante ao finalizar uma fila de revisão.

---

## 🧪 Critérios de Aceitação UAT

1. **Geração Automática** ✅: Marcar uma aula como concluída deve gerar de forma automatizada pelo menos 2 flashcards válidos na tabela SQLite.
2. **Dashboard Sync** ✅: A contagem de flashcards pendentes mostrada no Dashboard deve refletir fielmente o banco em tempo real e diminuir conforme as revisões são completadas.
3. **Cálculo py-fsrs** ✅: Responder `Again` deve redefinir a data `due` do card para revisão imediata (em minutos), enquanto responder `Easy` deve estendê-la por vários dias.
4. **Interface SPA Funcional** ✅: O carrossel de flip 3D deve responder suavemente aos comandos do mouse/teclado, apresentando perguntas e enviando feedbacks com transições fluidas.
