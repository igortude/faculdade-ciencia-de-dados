# ADSU — Relatório de Revisão de Código

> Data: 2026-07-06
> Escopo: Backend FastAPI + Frontend SPA + Serviços auxiliares

---

## Sumário Executivo

O projeto ADSU está funcional e bem estruturado, seguindo uma arquitetura limpa de routers + services. Foram identificadas **40 oportunidades de melhoria** distribuídas em 6 categorias. Três itens são **críticos** e devem ser corrigidos imediatamente.

---

## 🔴 Segurança (Crítico)

### 1. CORS aberto (`main.py:53-58`)

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # ❌ Aceita qualquer origem
    ...
)
```

**Recomendação:** Substituir `"*"` por domínios específicos em produção. Em desenvolvimento, usar `allow_origins=["http://localhost:8000", "http://localhost:3000"]`. Carregar lista de origens permitidas do `.env`.

```python
import os
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

### 2. Chaves SSH expostas no diretório raiz

Arquivos `ssh-key-2026-05-29.key` e `ssh-key-2026-05-29 (1).key` existem no filesystem. Estão no `.gitignore`, mas podem ter sido commitadas anteriormente.

**Recomendação:**
```bash
# Verificar histórico
git log --all --full-history -- "*.key"

# Se houver histórico, rotacionar imediatamente:
# 1. Gerar novo par de chaves
# 2. Substituir em todos os servidores
# 3. Remover do histórico com git-filter-repo ou BFG
# 4. Deletar arquivos antigos
```

### 3. Ausência total de autenticação e rate limiting

Todos os endpoints são públicos e sem proteção contra abuso.

**Recomendação:**
- Adicionar middleware de rate limiting (ex: `slowapi` ou `limits`)
- Para produção, implementar auth básico ou JWT (mesmo que single-user, proteger a API)
- Considerar `python-multipart` limits em endpoints que aceitam JSON grande

### 4. Stack traces internos expostos via `print()` (`reviews.py:104`)

```python
except Exception as e:
    print(f"Erro no processamento FSRS: {e}")  # ❌ Vaza detalhes internos
    raise HTTPException(...)
```

**Recomendação:** Usar `logger.exception()` que registra stack trace em arquivo sem expor ao cliente.

---

## 🟡 Performance

### 5. Query ineficiente em `reviews.py:46`

```python
pending_cards = get_pending_flashcards(datetime.max.replace(tzinfo=timezone.utc).isoformat())
card_data = next((c for c in pending_cards if c["card_id"] == request.card_id), None)
```

**Problema:** Carrega **todos** os flashcards do banco na memória para encontrar um por `card_id`.

**Recomendação:** Adicionar query direta em `database.py`:
```python
def get_flashcard_by_id(card_id: int) -> dict | None:
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM flashcards WHERE card_id = ?", (card_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None
```
E substituir em `reviews.py` para usar essa função.

### 6. Código duplicado em `ollama_service.py`

`stream_chat()` (linhas 22-84) e `generate_full_chat()` (linhas 87-145) compartilham ~40 linhas idênticas de construção de payload e options.

**Recomendação:**
```python
def _build_ollama_payload(
    message: str,
    model: str,
    system_prompt: str | None,
    history: list[dict] | None,
    options: dict | None,
) -> dict:
    default_options = {"num_ctx": 8192, "temperature": 0.7, "num_predict": 4096, "top_p": 0.9}
    if options:
        default_options.update(options)
    messages = []
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    messages.extend(history or [])
    messages.append({"role": "user", "content": message})
    return {"model": model, "messages": messages, "stream": True, "options": default_options}
```

### 7. Conexões SQLite abertas/fechadas repetidamente

`get_db_connection()` é chamada em cada função CRUD. Para carga moderada isso é aceitável, mas pode ser otimizado.

**Recomendação:** Usar context manager:
```python
from contextlib import contextmanager

@contextmanager
def get_db():
    conn = get_db_connection()
    try:
        yield conn
    finally:
        conn.close()
```

E refatorar funções para:
```python
def get_completed_lessons() -> list[dict]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT ...")
        return [dict(row) for row in cursor.fetchall()]
```

### 8. `get_or_create_collection()` chamada repetidamente em `memory_service.py`

Cada query em ChromaDB chama `_get_client()` + `get_or_create_collection()` novamente.

**Recomendação:** Cachear coleções no `_get_client()` ou criar um wrapper:
```python
_collection_cache: dict[str, chromadb.Collection] = {}

def get_collection(name: str) -> chromadb.Collection:
    if name not in _collection_cache:
        _collection_cache[name] = _get_client().get_or_create_collection(name)
    return _collection_cache[name]
```

---

## 🟡 Confiabilidade & Resiliência

### 9. SyntaxError em `memory_service.py:149`

```python
def record_lesson_completed(
    lesson_id: str, topic: str, semester: int, module: str, exercise_accuracy: float = 0.0,
) -> None:  # ❌ Vírgula extra antes do )
```

**Recomendação:** Remover a vírgula. Adicionar teste que execute `import app.services.memory_service` para detectar isso no CI.

### 10. Imports desnecessários dentro de funções (`database.py`)

```python
def save_flashcard(...):
    # Linha 236:
    from datetime import datetime, timezone  # ❌ Já importado no topo

def save_project(...):
    # Linha 341:
    from datetime import datetime, timezone  # ❌ Já importado no topo
```

**Recomendação:** Remover imports internos e usar os já declarados no topo do arquivo.

### 11. `hashlib.md5` importado inline (`lessons.py:239`)

```python
diff_id = hashlib.md5(...)  # ❌ Import não está no topo
```

**Recomendação:** Mover `import hashlib` para o topo do arquivo.

### 12. `review_log` descartado em `reviews.py:75`

```python
updated_card, review_log = scheduler.review_card(card, rating_enum, now_utc)
# review_log nunca é usado
```

**Recomendação:** Ou remover a variável (se não precisar) ou registrá-la em logging:
```python
logger.info(f"FSRS review: card_id={request.card_id}, rating={request.rating}, "
            f"next_due={updated_card.due.isoformat()}, "
            f"stability={updated_dict.get('stability', 0.0)}")
```

### 13. Uso de `print()` como logging em toda a codebase

Arquivos afetados: `main.py`, `ollama_service.py`, `quiz_service.py`, `reviews.py`.

**Recomendação:**
1. Adicionar configuração central de logging em `main.py`:
```python
import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
    handlers=[
        logging.FileHandler("adsu.log"),
        logging.StreamHandler()
    ]
)
```
2. Substituir todos os `print()` por `logger.info()`, `logger.warning()`, `logger.error()`.

### 14. Silenciamento de exceções sem log

```python
# lessons.py:251
except Exception:
    pass  # ❌ Sem log

# mentor_service.py:206
except Exception:
    pass  # ❌ Sem log
```

**Recomendação:**
```python
except Exception as e:
    logger.warning(f"Falha ao indexar aula no ChromaDB: {e}")
```

---

## 🟡 Manutenibilidade

### 15. Prompts LLM hardcoded como constantes longas

`MENTOR_SYSTEM_PROMPT` (linhas 19-47) e `CODER_SYSTEM_PROMPT` (linhas 49-68) em `mentor_service.py` somam ~50 linhas cada.

**Recomendação:** Mover para arquivos `.txt` em `app/prompts/`:
```
app/prompts/
  mentor_system.txt
  coder_system.txt
  exercise_evaluator.txt
  hint_generator.txt
  flashcard_generator.txt
```

E carregar:
```python
def load_prompt(name: str) -> str:
    path = Path(__file__).parent.parent / "prompts" / name
    return path.read_text(encoding="utf-8")
MENTOR_SYSTEM_PROMPT = load_prompt("mentor_system.txt")
```

### 16. `SUGGESTED_TOPICS` embutido no código (46 tópicos)

**Recomendação:** Mover para `data/curriculum.json`:
```json
{
  "1": [
    {"topic": "Variáveis e Tipos de Dados em Python", "module": 1, "icon": "🐍"},
    ...
  ],
  "2": [...]
}
```

Carregar no startup:
```python
with open("data/curriculum.json") as f:
    SUGGESTED_TOPICS: dict[int, list[dict]] = {int(k): v for k, v in json.load(f).items()}
```

### 17. `FALLBACK_PROJECTS` misturado com lógica de negócio (`project_service.py`)

**Recomendação:** Extrair para `data/fallback_projects.json` e carregar no módulo.

### 18. `normalize_topic_id()` duplicada ou espalhada

Definida em `lessons.py:48`, mas a lógica de slugificação deve ser única no projeto.

**Recomendação:** Mover para `app/utils.py`:
```python
# app/utils.py
import unicodedata
import re

def slugify(text: str) -> str:
    normalized = unicodedata.normalize('NFD', text)
    normalized = "".join(c for c in normalized if not unicodedata.combining(c))
    normalized = normalized.lower()
    normalized = re.sub(r'[^a-z0-9]+', '-', normalized)
    return normalized.strip('-')
```

### 19. Ausência de modelagem Pydantic para respostas complexas

O endpoint `/health` retorna dicionário solto. Qualquer alteração na resposta quebra o frontend silenciosamente.

**Recomendação:**
```python
class ServiceStatus(str, Enum):
    OK = "ok"
    ERROR = "error"
    DEGRADED = "degraded"

class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"]
    version: str
    services: dict[str, ServiceStatus]
    collections: dict[str, int]
    student: StudentHealth

class StudentHealth(BaseModel):
    lessons_completed: int
    streak: int
    reviews_pending: int
```

### 20. `adsu.service` com caminhos hardcoded

```ini
# /home/usuario/Cientista_Dados
WorkingDirectory=/home/usuario/Cientista_Dados
ExecStart=/home/usuario/Cientista_Dados/venv/bin/uvicorn ...
```

**Recomendação:** Usar variáveis ou tornar relativo:
```ini
WorkingDirectory=%h/Cientista_Dados
Environment="PATH=%h/Cientista_Dados/venv/bin:%h/.local/bin:%h/.local/bin:%h/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin"
```

---

## 🟢 Type Safety & Pydantic

### 21. `Settings` como classe manual (`app/config.py`)

```python
class Settings:
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    PORT: int = int(os.getenv("PORT", "8000"))  # ❌ Sem validação
```

Caso `PORT="abc"`, o servidor quebra no startup com erro genérico.

**Recomendação:**
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    MENTOR_MODEL: str = "qwen3:8b"
    CODER_MODEL: str = "deepseek-coder:6.7b-instruct-q4_K_M"
    TAVILY_API_KEY: str = ""
    CHROMA_PATH: str = "./data/chroma"
    PORT: int = 8000
    ALLOWED_ORIGINS: str = "http://localhost:8000"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @field_validator("PORT")
    @classmethod
    def validate_port(cls, v: int) -> int:
        if not 1 <= v <= 65535:
            raise ValueError(f"PORT deve estar entre 1 e 65535, recebido: {v}")
        return v

settings = Settings()  # type: ignore
```

> **Nota:** Será necessário instalar `pydantic-settings`.

### 22. Schemas com tipagem genérica

```python
# chat.py
history: list[dict] | None = None  # ❌ dict genérico

# lessons.py
lesson_sections: dict | None = None  # ❌ dict genérico
```

**Recomendação:**
```python
from typing import Literal

class ChatMessage(BaseModel):
    role: Literal["user", "assistant", "system"]
    content: str

class LessonSection(BaseModel):
    title: str
    content: str
```

### 23. `CompleteProjectRequest` sem validação de URL

```python
class CompleteProjectRequest(BaseModel):
    github_url: Optional[str] = None  # ❌ Aceita qualquer string
```

**Recomendação:**
```python
from pydantic import HttpUrl

class CompleteProjectRequest(BaseModel):
    project_id: int
    student_notes: str = Field(..., min_length=1)
    github_url: HttpUrl | None = None
```

### 24. Imports desnecessários de `typing` legado (`projects.py:8`)

```python
from typing import Optional, List, Dict, Any  # ❌ Python 3.10+ suporta | nativo
```

**Recomendação:** Remover e usar sintaxe nativa:
```python
# Remover a linha acima e usar:
list[dict[str, Any]] | None
```

### 25. Retorno de `health()` sem modelagem

Sem schema Pydantic, o Swagger UI mostra genérico `dict[str, Any]`, perdendo documentação automática.

**Recomendação:** Criar `HealthResponse(BaseModel)` como mostrado no item 19.

---

## 🟢 Logging

### 26. Ausência de configuração central de logging

**Recomendação:** Criar `app/logging_config.py`:
```python
import logging
import sys

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler("adsu.log", encoding="utf-8")
        ]
    )
    # Silenciar bibliotecas verbosas
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("chromadb").setLevel(logging.WARNING)
```

E chamar no `main.py` antes de criar o app.

### 27. `logger` instanciado sem configuração (`research_service.py:13`)

O `logging.getLogger("adsu.research")` retorna um logger sem handler configurado. Se `setup_logging()` for chamado no main, resolve automaticamente.

### 28. Ausência de logging no `ollama_service.py`

**Recomendação:**
```python
import logging
logger = logging.getLogger("adsu.ollama")

async def stream_chat(...):
    logger.debug(f"Stream chat: model={model}, msg_len={len(message)}")
    ...
    except httpx.TimeoutException:
        logger.error("Timeout ao comunicar com Ollama")
        raise
```

---

## 🟢 Testes

### 29. Ausência de estrutura de testes profissional

**Recomendação:** Estrutura:
```
tests/
  conftest.py          # Fixtures globais (DB em memória, mocks)
  unit/
    test_lesson_generator.py
    test_mentor_service.py
    test_quiz_service.py
  integration/
    test_api_lessons.py
    test_api_reviews.py
    test_api_chat.py
  e2e/
    test_flow_complete_lesson.py
```

### 30. Fixtures para DB em memória (`conftest.py`)

```python
import sqlite3
import pytest
import tempfile
import os

@pytest.fixture
def db_connection():
    """Banco SQLite temporário em memória para testes."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    yield conn
    conn.close()

@pytest.fixture
def temp_chroma(tmp_path):
    """ChromaDB temporário para testes."""
    chroma_path = str(tmp_path / "chroma")
    yield chroma_path
```

### 31. Mocks para services externos

```python
import respx
import httpx

@pytest.fixture
def mock_ollama():
    with respx.mock:
        respx.post("http://localhost:11434/api/chat").mock(
            return_value=httpx.Response(200, text='{"message":{"content":"teste"},"done":true}\n')
        )
        yield
```

### 32. Configurar coverage mínimo

```bash
# Adicionar ao requirements.txt:
pytest==8.3.0
pytest-asyncio==0.23.0
pytest-cov==5.0.0
respx==0.21.0

# pytest.ini
[pytest]
asyncio_mode = auto
addopts = --cov=app --cov-report=term-missing --cov-fail-under=80
```

### 33. Testes de integração com TestClient

```python
from fastapi.testclient import TestClient

@pytest.fixture
def client():
    from main import app
    return TestClient(app)

def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert "status" in response.json()
```

---

## 🟢 Frontend

### 34. `app.js` com 1241+ linhas em arquivo único

**Recomendação:** Modularizar:
```
app/static/js/
  api.js           # Cliente HTTP (fetch + SSE)
  router.js        # SPA navigation (AppRouter)
  lesson-viewer.js # LessonViewer class
  exercise-manager.js # ExerciseManager class
  dashboard.js     # AdsuApp / dashboard logic
  main.js          # Entry point
```

Usar ES modules:
```javascript
// main.js
import { AppRouter } from './router.js';
import { LessonViewer } from './lesson-viewer.js';
```

### 35. `styles.css` com 2625 linhas sem organização por camada

**Recomendação:** Agrupar por camada e usar CSS custom properties:
```css
:root {
    --color-bg-primary: hsl(224, 71%, 4%);
    --color-bg-secondary: hsl(224, 71%, 8%);
    --color-accent-blue: hsl(217, 91%, 60%);
    --color-accent-violet: hsl(263, 70%, 60%);
    --color-text-primary: hsl(0, 0%, 95%);
    --color-text-secondary: hsl(0, 0%, 70%);
    --radius-sm: 6px;
    --radius-md: 12px;
    --radius-lg: 20px;
    --shadow-glow: 0 0 30px hsla(263, 70%, 50%, 0.3);
}
```

### 36. Ausência de sanitização de HTML no markdown renderizado

```javascript
// app.js — dangerously usa innerHTML com marked.parse()
container.innerHTML = marked.parse(text);  # ❌ XSS risk
```

**Recomendação:**
```html
<!-- Adicionar DOMPurify -->
<script src="https://cdn.jsdelivr.net/npm/dompurify@3.0.6/dist/purify.min.js"></script>
```
```javascript
const clean = DOMPurify.sanitize(marked.parse(text));
container.innerHTML = clean;
```

### 37. Ausência de estado offline no frontend

**Recomendação:**
```javascript
async function fetchWithRetry(url, options = {}, retries = 3) {
    for (let i = 0; i < retries; i++) {
        try {
            const res = await fetch(url, options);
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return await res.json();
        } catch (err) {
            if (i === retries - 1) throw err;
            await new Promise(r => setTimeout(r, 1000 * (i + 1)));
        }
    }
}
```

### 38. Tooltips do sidebar não acessíveis via teclado

**Recomendação:** Adicionar `tabindex` e listeners de `focus/blur` além de `mouseenter/mouseleave`.

---

## 🟢 Dependências

### 39. `chromadb==0.5.3` desatualizado

A versão 0.5.3 é de 2024. Versões mais recentes contêm correções de segurança e performance.

**Recomendação:**
```
chromadb>=0.5.11
```

### 40. `fsrs` sem versão fixada

```diff
- fsrs
+ fsrs==5.0.0
```

### 41. Dependências ausentes no `requirements.txt`

Adicionar:
```
pydantic-settings==2.5.0
pytest==8.3.0
pytest-asyncio==0.23.0
pytest-cov==5.0.0
respx==0.21.0
```

### 42. `adsu.service` sem `RestartSec` e `User` definidos

```ini
[Service]
User=usuario
RestartSec=5
StartLimitIntervalSec=0  # Sem limite de restart
```

---

## 📋 Matriz de Prioridades

| ID | Item | Severidade | Categoria | Esforço |
|---|---|---|---|---|
| 1 | CORS aberto | 🔴 Crítico | Segurança | Baixo |
| 2 | Chaves SSH expostas | 🔴 Crítico | Segurança | Médio |
| 3 | Sem auth/rate limit | 🔴 Crítico | Segurança | Alto |
| 4 | Stack traces em `print()` | 🔴 Crítico | Segurança | Baixo |
| 9 | SyntaxError em `memory_service.py` | 🔴 Crítico | Confiabilidade | Baixo |
| 5 | Query full-table em `reviews.py` | 🟡 Alto | Performance | Baixo |
| 6 | Código duplicado em `ollama_service` | 🟡 Alto | Manutenibilidade | Médio |
| 10-11 | Imports dentro de funções | 🟡 Médio | Confiabilidade | Baixo |
| 12 | `review_log` descartado | 🟡 Médio | Confiabilidade | Baixo |
| 13-14 | `print()` como logging | 🟡 Médio | Observabilidade | Médio |
| 21 | Settings sem BaseSettings | 🟡 Médio | Type Safety | Médio |
| 22-24 | Schemas sem tipagem | 🟡 Médio | Type Safety | Baixo |
| 15-18 | Dados hardcoded | 🟢 Baixo | Manutenibilidade | Médio |
| 34-38 | Frontend monolítico | 🟢 Baixo | Frontend | Alto |
| 29-33 | Testes | 🟢 Baixo | Qualidade | Alto |
| 39-42 | Dependências | 🟢 Baixo | Deploy | Baixo |

---

## 🛠️ Plano de Ação Sugerido

**Sprint 1 (Semana 1) — Críticos:**
1. Corrigir SyntaxError em `memory_service.py`
2. Aplicar CORS restrito + variável `.env`
3. Substituir `print()` por `logger` em `main.py`, `reviews.py`, `quiz_service.py`
4. Adicionar `setup_logging()` central
5. Verificar e rotacionar chaves SSH
6. Otimizar query de `reviews.py` (busca direta por `card_id`)

**Sprint 2 (Semana 2) — Performance + Type Safety:**
7. Extrair `_build_ollama_payload()` em `ollama_service.py`
8. Adicionar `field_validator` em `Settings`
9. Melhorar tipagem dos schemas Pydantic
10. Adicionar logging no `ollama_service.py`
11. Mover `normalize_topic_id()` para `utils.py`

**Sprint 3 (Semana 3) — Manutenibilidade:**
12. Mover prompts LLM para arquivos `.txt`
13. Mover `SUGGESTED_TOPICS` + `FALLBACK_PROJECTS` para JSON
14. Cachear coleções ChromaDB
15. Adicionar `setup_logging` com handlers de arquivo

**Sprint 4 (Semana 4) — Qualidade:**
16. Configurar pytest + coverage ≥80%
17. Escrever fixtures e mocks básicos
18. Atualizar `chromadb` e fixar versão de `fsrs`

**Sprint 5 (Opcional) — Frontend:**
19. Adicionar DOMPurify
20. Planejar modularização de `app.js`
