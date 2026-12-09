# 🎓 ADSU — Alternative Data Science University

Plataforma pessoal de estudo de Ciência de Dados guiada por IA. Não é um
chatbot: é uma universidade — com grade, trilha, mentor com memória, revisão
espaçada e projetos de portfólio.

> Projeto pessoal em desenvolvimento. A visão completa do produto está em
> [`docs/VISAO-PRODUTO.md`](docs/VISAO-PRODUTO.md).

## O que tem dentro

- **Mentor IA com contexto permanente** — sabe quem é o aluno, o nível real, a
  grade inteira do curso e em qual aula ele está. Não pergunta "qual curso você
  quer fazer?".
- **Aulas em 9 seções** — objetivo, conceito intuitivo, técnica, código
  comentado, output esperado, exercício guiado, exercício independente, revisão
  e próximo passo.
- **Ensino socrático** — o mentor não entrega o código do exercício; dá pistas
  e só mostra a solução depois de duas tentativas reais.
- **Revisão espaçada (FSRS)** — flashcards gerados a partir das aulas.
- **Pesquisa web** (Tavily) quando a pergunta exige dado fresco.
- **Execução de código** com sandbox local.
- **Múltiplos modelos** — Ollama local (grátis, offline) ou Arena.ai, incluindo
  os routers `coding-router-preview` e `claude-coding-router-preview`.
- **Memória semântica** com ChromaDB: recupera notas de aulas anteriores.
- **Acervo pessoal** — PDFs, páginas e trechos que o aluno adiciona viram fonte
  de consulta do mentor, com citação. Não treina o modelo: dá biblioteca a ele.
- **Guia de primeiro contato** — apresentação que abre sozinha na primeira vez
  e ensina o método, a rotina e o plano de 90 dias.

## Stack

| Camada | Tecnologia |
|---|---|
| API | FastAPI 0.115 + Uvicorn |
| LLM | Ollama (local) ou API OpenAI-compatível (Arena.ai) |
| Memória | ChromaDB 0.5 |
| Dados | SQLite + FSRS |
| Front | HTML/CSS/JS puro (sem build) |

## Rodando localmente

Requisito: **Python 3.11** (`chromadb 0.5.3` não roda em 3.13+).

```bash
python3.11 -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env      # preencha as chaves que for usar
./venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000
```

Abra <http://127.0.0.1:8000>. Health check: `GET /health`.

### Modelos

- **Local (padrão):** precisa do [Ollama](https://ollama.com) em `localhost:11434`
  com um modelo instalado (`ollama pull qwen2.5-coder:3b`).
- **Arena.ai (opcional):** preencha `ARENA_API_KEY` no `.env`. Os routers
  aparecem no seletor de modelo e escolhem sozinhos o melhor modelo upstream.

### Testes

```bash
./venv/bin/python -m pytest -q
```

## Personalização do mentor

O mentor lê o perfil do aluno de `app/context/student_profile.md` (não
versionado) e a persona/regras de `app/services/mentor_context.py`.

```bash
cp app/context/student_profile.example.md app/context/student_profile.md
# edite com seus dados
```

Sem esse arquivo o mentor funciona, mas deixa de personalizar nível e trilha.

## Estrutura

```
app/
  context/            # perfil do aluno (privado) + exemplo
  routers/            # endpoints FastAPI
  services/           # mentor, LLM, memória, aulas, quizzes, projetos
  static/             # front-end
docs/VISAO-PRODUTO.md # visão completa do produto
docs/CURRICULO.md     # por que a ordem do curso é esta
docs/ACERVO.md        # como o aluno ensina o modelo com o próprio material
docs/PRIMEIROS-PASSOS.md # guia do dia 1 e plano de 90 dias
DEPLOY.md             # deploy com systemd
main.py               # entrada
```

## Deploy

Serviço systemd de usuário, Ollama como dependência e degradação graciosa
quando o modelo local cai: veja [`DEPLOY.md`](DEPLOY.md).

## Segurança

- O app **não tem autenticação**. Escuta em `127.0.0.1` por padrão.
- O sandbox de execução de código é adequado para uso local, **não** para
  exposição pública.
- `.env`, banco local e dossiê do aluno não são versionados.

## Privacidade e dados

Este repositório foi auditado para poder ficar público.

- Nenhum dossiê, banco de estudo, PDF enviado ao Acervo ou histórico de
  conversa é versionado.
- `app/context/student_profile.md`, `data/` e `.env` estão no `.gitignore`.
- Exercícios soltos (`exercicios/` e `ex.py`) são material de estudo local e
  também ficam fora do versionamento.
- Chaves são lidas de `.env`; o repositório só publica `.env.example` com
  placeholders.
- O histórico foi reescrito para remover uma chave exposta acidentalmente.
  A chave antiga deve ser considerada comprometida e revogada no provedor.
- Se você clonou uma versão anterior, apague o clone e faça um novo: os
  commits antigos contêm o segredo.

O app é single-user e não tem autenticação. Para acessar de fora da máquina,
use túnel SSH ou VPN — não abra a porta na internet.

## Licença

A definir.
