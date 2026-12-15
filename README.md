# 🎓 ADSU — AI & Data Skills University

Plataforma pessoal de estudo de **IA, dados e inglês técnico**, guiada por IA.
Não é um chatbot: é uma universidade — com grade, três trilhas, mentor com
memória, revisão espaçada e projetos de portfólio.

> Projeto pessoal em desenvolvimento. A visão completa do produto está em
> [`docs/VISAO-PRODUTO.md`](docs/VISAO-PRODUTO.md).

<p align="center">
  <img src="docs/capturas/02-aula-gerada.png" alt="Aula gerada pelo mentor com modelo local: objetivo, conceito intuitivo e explicação técnica">
</p>

## Por que existe

Estou no Tecnólogo em Ciência de Dados e queria estudar com método, não só
assistir aula. Faltava alguém que soubesse em que ponto eu estava, me fizesse
tentar antes de dar a resposta e cobrasse revisão. A ADSU é esse professor
particular, rodando na minha máquina.

## Telas

As capturas usam dados de demonstração e o modelo local `qwen2.5-coder:3b`.

| | |
|---|---|
| <img src="docs/capturas/01-guia-de-inicio.png" alt="Guia de início: método, rotina e plano de 90 dias"> | <img src="docs/capturas/03-mentor.png" alt="Mentor IA respondendo com exemplo de código"> |
| **Guia de início** — método, rotina e plano de 90 dias | **Mentor IA** — sabe em que aula o aluno está |
| <img src="docs/capturas/04-acervo.png" alt="Acervo com material indexado pelo aluno"> | <img src="docs/capturas/05-dashboard.png" alt="Dashboard com progresso, sequência de estudo e próxima aula"> |
| **Acervo** — PDFs, páginas e trechos que o mentor consulta | **Dashboard** — progresso, sequência e próxima aula |

## O que tem dentro

- **Mentor IA com contexto permanente** — sabe quem é o aluno, o nível real, a
  grade inteira das três trilhas e em qual aula ele está. Não pergunta "qual
  curso você quer fazer?". É especialista em **Ciência de Dados, Engenharia de
  IA e Inglês técnico**: responde sobre LLMs, RAG e agentes mesmo quando a aula
  do dia é de pandas, e diz em qual trilha cada assunto aparece.
- **Aulas em 9 seções** — objetivo, conceito intuitivo, técnica, código
  comentado, output esperado, exercício guiado, exercício independente, revisão
  e próximo passo.
- **Outra explicação, mesmo assunto** — quando a aula não ficou clara, o botão
  "Nova versão" pede ao mentor uma reescrita com outra analogia, outros exemplos
  e outro exercício. As versões ficam guardadas (5 por tópico, ajustável em
  `ADSU_LESSON_VERSIONS`) e um seletor deixa voltar à que entendeu melhor.
- **Aula em voz alta** — leitura narrada das aulas curadas (vozes neurais
  gratuitas do Edge, com cache). O áudio só é gerado quando o aluno clica em
  "Ouvir Aula"; abrir a aula não sintetiza nada. Lê só o texto: blocos de código
  ficam de fora. O player volta/avança 10 s, deixa arrastar a barra de posição e
  muda a velocidade (0,6x–1,5x); o cache tem painel no Dashboard com teto de
  espaço ajustável.
- **Resposta do mentor em voz alta** — botão "Ouvir" em cada resposta. O MP3 é
  gerado na hora do clique, fica numa pasta temporária fora do painel de cache
  e é apagado ao terminar a reprodução e ao fechar a janela. Cada nova escuta
  baixa de novo: nada de áudio acumulado.
- **Modo tela cheia** — a aula abre como modal sobre a interface, com coluna de
  leitura limitada e rolagem própria.
- **Ensino socrático** — o mentor não entrega o código do exercício; dá pistas
  e só mostra a solução depois de duas tentativas reais.
- **Pós-correção** — depois do certo/errado o aluno pergunta por que errou, pede
  um exemplo e complementa a resposta; o mentor corrige de novo considerando a
  resposta original + o complemento.
- **Revisão espaçada (FSRS)** — flashcards gerados a partir das aulas.
- **Pesquisa web** (Tavily) quando a pergunta exige dado fresco.
- **Execução de código** na própria máquina, com tempo limite e sem acesso
  às chaves do `.env` (veja [Segurança](#segurança)).
- **Múltiplos modelos** — Ollama local (grátis, offline) ou Arena.ai, incluindo
  os routers `coding-router-preview` e `claude-coding-router-preview`.
- **Memória semântica** com ChromaDB: recupera notas de aulas anteriores.
- **Acervo pessoal** — PDFs, páginas e trechos que o aluno adiciona viram fonte
  de consulta do mentor, com citação. Não treina o modelo: dá biblioteca a ele.
- **Guia de primeiro contato** — apresentação que abre sozinha na primeira vez
  e ensina o método, a rotina e o plano de 90 dias.

## Três trilhas

A ADSU começou como curso de **Ciência de Dados**. Agora ela também hospeda
**Engenharia de IA**, adaptada para quem nunca estudou IA, e **Inglês técnico**,
que ensina a ler documentação, ler mensagem de erro e escrever no contexto de IA.

| Trilha | Estágios | Progresso |
|---|---|---|
| 🎓 Ciência de Dados | 4 semestres, 61 tópicos | separado |
| 🤖 Engenharia de IA | Fundação + Python + Bloco 1 (21 tópicos no piloto) | separado |
| 🇬🇧 Inglês técnico | 3 módulos (6 tópicos) | separado |

As aulas de IA e de inglês técnico são **curadas em markdown**, escritas à mão e
versionadas em `app/content/`. Motivo: o modelo local pequeno repetia frases e
inventava exemplos fora do tema. O arquivo curado é servido direto (resposta
imediata, sem custo de geração); o mentor continua atuando no chat, e você pode
escolher qual modelo responde — inclusive os routers da Arena.ai.

O inglês técnico tem uma regra própria: a **explicação é em português**, mas o
material de estudo (doc, erro, prompt) aparece em inglês com a tradução logo ao
lado — sem traduzir palavra por palavra. A narração usa vozes `en-US`/`en-GB`
(Aria, Guy, Sonia), escolhidas automaticamente ao entrar na trilha.

Quando um tópico ainda não tem aula curada, as trilhas curadas usam o modelo do
seletor em vez do modelo local pequeno. O teste `test_curated.py` falha se
algum tópico de trilha curada ficar sem aula escrita, sem as 9 seções ou sem
tradução ao lado nos textos em inglês.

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
  content/            # aulas curadas em markdown (trilhas de IA e inglês)
  routers/            # endpoints FastAPI
  services/           # mentor, LLM, memória, aulas, quizzes, projetos
  static/             # front-end
docs/VISAO-PRODUTO.md # visão completa do produto
docs/CURRICULO.md     # por que a ordem do curso é esta
docs/TRILHA-IA-COMPLEMENTOS.md # o que falta no roadmap de IA e por quê
docs/ACERVO.md        # como o aluno ensina o modelo com o próprio material
docs/PRIMEIROS-PASSOS.md # guia do dia 1 e plano de 90 dias
DEPLOY.md             # deploy com systemd
main.py               # entrada
```

## Deploy

Serviço systemd de usuário, Ollama como dependência e degradação graciosa
quando o modelo local cai: veja [`DEPLOY.md`](DEPLOY.md).

## Segurança

A ADSU é feita para **um usuário, na própria máquina**. Ela não tem login e
executa o código Python que o aluno escreve, então as proteções são estas:

- **Só escuta em `127.0.0.1`.** Para acessar de fora, use túnel SSH ou VPN;
  não abra a porta na internet.
- **Só atende `Host` localhost/127.0.0.1**, o que bloqueia *DNS rebinding*
  (um site externo apontando o próprio domínio para a sua máquina).
- **Recusa escrita vinda de outros sites** (`Origin` diferente → 403),
  inclusive POST simples que não passa por preflight de CORS.
- **O código do aluno não vê as chaves**: roda em processo separado, com
  `python -I`, ambiente mínimo e tempo limite de 15 s. Não é um sandbox de
  segurança: ele tem as permissões do seu usuário.
- **Respostas do modelo são sanitizadas** (DOMPurify) antes de virar HTML, e
  as bibliotecas do CDN têm versão fixa com verificação de integridade (SRI).
- `test_seguranca.py` cobre essas proteções.

## Privacidade e dados

- Nenhum dossiê, banco de estudo, PDF enviado ao Acervo ou histórico de
  conversa é versionado.
- `app/context/student_profile.md`, `data/` e `.env` estão no `.gitignore`.
- Exercícios soltos (`exercicios/` e `ex.py`) são material de estudo local e
  também ficam fora do versionamento.
- Chaves são lidas de `.env`; o repositório só publica `.env.example` com
  placeholders.

## Licença

A definir.
