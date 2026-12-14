# Trilha de Engenharia de IA — o que falta depois do roadmap

Este documento responde a uma pergunta prática: **o roadmap
[`caio-moliveira/ai-engineer-roadmap`](https://github.com/caio-moliveira/ai-engineer-roadmap)
já cobre o que o mercado pede em 2026?** A resposta curta é: cobre muito bem a
parte de *aplicação* (RAG, agentes, fine-tuning) e deixa lacunas justamente na
camada que separa "demo" de "sistema em produção".

Levantamento feito em **14/12/2026**, contra o HEAD do repositório
(`2026-11-24`) e contra análise de vagas publicada em 2026.

---

## 1. O que foi verificado (e como)

| Verificação | Resultado |
|---|---|
| Arquivos de conteúdo no repo | 58 de 78 `.md` (os 20 restantes são skills internas em `.agents/` e `.claude/`) |
| Ingestão no Acervo da ADSU | 58/58, HEAD `2026-11-24`, nenhum arquivo do curso faltando |
| Estrutura | 6 blocos, 39 módulos |
| Módulo mais curto | `03-ai-agents/09-agents-in-production` — **8 linhas, é só uma despedida** |
| Termos ausentes no conteúdo | `GitHub Actions`, `A/B test`, `system design`, `LGPD`, `AI Act`, `PII`, `Kubernetes`, `Terraform`, `context engineering`, `OWASP` (1 menção), `exfiltração` |

Ou seja: a estrutura promete "agentes em produção", "guardrails e segurança" e
"deploy seguro", mas **quem procura por isso no texto não encontra o conteúdo**.

---

## 2. Onde o roadmap é forte

Não precisa mexer nestes pontos — eles estão acima da média do mercado:

- **RAG de ponta a ponta** — ingestão, embeddings, vector DBs, híbrido,
  reranking, Graph RAG, avaliação com RAGAS, produção com Langfuse.
- **Agentes com LangGraph** — estado, memória, tools/MCP, human-in-the-loop,
  multi-agente, deep agents.
- **Fine-tuning com critério** — o módulo "Raio-X: prompt vs RAG vs FT" é raro e
  ensina a *não* treinar quando não vale a pena.
- **Custo e latência** aparecem em 38 arquivos; não é um bloco, mas está no ar.
- **Modelos de decisão (Bloco 6)** — é o diferencial mais original do roadmap:
  rotear/classificar/verificar sem gastar tokens de LLM.

---

## 3. O que o mercado pede e o roadmap não ensina

Base: análise de **3.449 vagas de AI Engineer** (InterviewStack, maio/2026).

| Competência | % das vagas | No roadmap |
|---|---:|---|
| Python | 71% | ✅ bem coberto |
| LLMs | 66% | ✅ bem coberto |
| RAG | 40% | ✅ bem coberto |
| AWS / Azure / GCP (qualquer uma) | **47%** | ⚠️ menções soltas, sem módulo |
| APIs | 33% | ✅ FastAPI |
| Monitoring / observabilidade | **31% / 19%** | ⚠️ só via Langfuse no RAG |
| CI/CD | **24%** | ❌ zero menção a GitHub Actions |
| A/B testing / experimentação | **24%** | ❌ zero |
| Docker | 18% | ⚠️ citado, não ensinado |
| Kubernetes | 16% | ❌ 1 menção |
| System design (entrevista) | 6% | ❌ zero |

Números que mudam a estratégia:

- **Só 6% das vagas são explicitamente entry-level.** A porta é estreita: o que
  abre é **um projeto real publicado**, não mais um curso.
- **O prêmio salarial não está em RAG nem LangChain** (já são base). Está na
  camada de plataforma: sistemas distribuídos (+US$ 34 mil), Kafka (+25,5),
  Spark (+24), Snowflake (+24), e também observabilidade e MLOps.
- Traduzindo para iniciante: **CI/CD + nuvem + observabilidade + avaliação**
  valem mais, hoje, do que um quarto framework de agente.

---

## 4. Lacunas por prioridade

### P0 — fecha lacuna que aparece em entrevista

**4.1 Agentes e RAG em produção (substituir o módulo stub)**
O módulo 09 do Bloco 3 tem 8 linhas. O que deveria estar lá:
contratos de tool (schema, timeout, retry, idempotência), orçamento de
passos/tokens, circuit breaker, fallback de modelo, dead-letter de tarefas,
versionamento de prompt, rollout gradual e rollback.

**4.2 Avaliação como portão de CI, não como relatório**
O RAGAS do Bloco 2 mede RAG offline. Falta o que o mercado chama de eval gate:
dataset dourado versionado, juiz LLM com rubrica, teste de regressão a cada PR,
e critério numérico de "não pode piorar". Sem isso, toda mudança de prompt é fé.

**4.3 Segurança de aplicação LLM**
Hoje: 5 arquivos citam prompt injection, 1 cita OWASP, 0 citam exfiltração.
Falta o modelo de ameaça: injeção direta e indireta (documento envenenado),
exfiltração via tool, permissões mínimas por ferramenta, sandbox de execução,
filtro de saída, PII na entrada, e o mapa do OWASP LLM Top 10.

**4.4 Deploy com CI/CD e nuvem**
Zero GitHub Actions. Sem isso o aluno não consegue responder "como isso chega
em produção?" — que é a pergunta central da vaga. Conteúdo mínimo: Docker,
GitHub Actions (test → build → deploy), um provedor gerenciado (Bedrock,
Vertex ou Azure OpenAI), segredos, health check, canary e rollback.

### P1 — diferencia sem inflar

**4.5 Experimentação e métricas de produto**
A/B testing aparece em 24% das vagas e em 0 arquivos do roadmap. O que entra:
eval offline vs online, métrica norte (taxa de tarefa concluída, custo por
tarefa, p95 de latência), como rodar um teste com pouco tráfego.

**4.6 Context engineering**
RAG e memória tocam o assunto, mas o termo não existe no roadmap. O que entra:
montagem do contexto (system + retrieved + tools + histórico), compactação,
orçamento de tokens, ordem do que entra no prompt e por que modelos pequenos
copiam o final do contexto.

**4.7 Voz e tempo real (opcional)**
Só 2 arquivos citam voz. Relevante se o objetivo for atendimento/telefonia:
STT → LLM → TTS em streaming, interrupção, orçamento de latência.

**4.8 Projeto por estágio (o "capstone" que o roadmap não tem)**
O roadmap entrega aulas e exercícios, mas nenhum **entregável**: o aluno termina
o Bloco 1 sem nada que possa mostrar. Um segundo roadmap analisado em 14/12/2026
(Coders University, 12 módulos) resolve isso prometendo "12 projetos" — o número
é marketing, a ideia é certa. Proposta enxuta, um projeto por estágio:

| Estágio | Projeto | Prova |
|---|---|---|
| Fundação | script que chama uma API de modelo e devolve JSON validado | roda com 5 casos e mostra taxa de acerto |
| Bloco 1 | backend FastAPI com banco híbrido (SQLite + vetorial) | endpoint responde e o README mostra curl + custo |
| Bloco 2 (RAG) | RAG sobre um acervo próprio | pergunta real respondida com citação da fonte |
| Bloco 3 (agentes) | agente com 2 tools e limite de passos | task concluída com log de cada passo |

Critério de "pronto" igual para todos: **URL ou comando de execução, README de
5 linhas e custo medido**. É isso que ocupa o lugar de "experiência" na primeira
entrevista, quando só 6% das vagas são entry-level.

### P2 — depois do primeiro emprego

- **System design para IA** (pergunta clássica de entrevista sênior).
- **Kubernetes/Helm, Terraform, filas (Kafka/SQS), Spark** — são os maiores
  prêmios salariais, mas cobram base de engenharia que se ganha trabalhando.
- **Governança: LGPD, EU AI Act, PII, retenção, auditoria** — 0 menções; pesa
  mais em banco, saúde e setor público.
- **Portfólio e processo seletivo** — 0 menções a portfólio ou entrevista.

---

## 5. Ordem recomendada

Para quem está começando hoje, e não para quem já é sênior:

1. **Terminar o Bloco 1** (Fundação + Fundamentos) — é o que destrava código.
2. **Bloco 2 (RAG)** com a aula de avaliação tratada como portão, não leitura.
3. **P0 novo: produção + segurança + CI/CD** — é o que transforma "fiz um RAG"
   em "opero um RAG".
4. **Bloco 3 (agentes)** já sabendo medir e proteger o que se constrói.
5. **Bloco 5 (fine-tuning)** por último: é o menos pedido e o mais caro de errar.
6. **Um projeto publicado** com URL, README e custo medido — vale mais que o
   Bloco 6 inteiro na primeira entrevista.

O Bloco 6 (modelos de decisão) é excelente, mas é **aprofundamento**, não
porta de entrada. Ele rende muito depois que você já tem um sistema rodando,
porque aí a economia de token e latência é real.

---

## 6. Fontes

- InterviewStack, *AI Engineer Skills Companies Want in 2026: 3,449-Posting
  Analysis* (maio/2026) — frequências, senioridade e prêmios salariais.
- JobsByLevel, *AI engineer skills: what 809 job postings ask for* (dez/2026).
- FutureAGI, *Evaluating GenAI in Production 2026* — eval gate, gateway,
  camadas de guardrail.
- Andrii Furmanets, *AI Agents in 2026: Tools, Memory, Evals, and Guardrails* —
  contratos de tool, estado, eval e guardrail como sistema.
- `caio-moliveira/ai-engineer-roadmap`, HEAD `2026-11-24` — contagem de linhas
  e busca por termo em todos os `.md` de conteúdo.
- Coders University, *roadmap de 12 módulos* (imagem de 14/12/2026) — usado só
  para comparar cobertura; as descrições dos módulos não estavam legíveis.

> Números de mercado são de uma amostra de vagas dos EUA; servem para ordenar
> prioridade, não como promessa de contratação no Brasil.

---

## 7. O que já foi escrito depois deste levantamento

Para este documento não envelhecer mentindo, o que já saiu do papel:

| Item | Onde está | Status |
|---|---|---|
| Prompt engineering como programação | `estagio-0/` (Fundação, módulo 2) | ✅ aula curada |
| **Estágio de Python (9 aulas)** | `estagio-1/` | ✅ coleções, fluxo, funções, erros, arquivos/JSON/HTTP, classes, async, pytest + projeto |
| Engenheiro de software com IA (spec, revisão, teste) | `estagio-2/` (Bloco 1, módulo 3) | ✅ aula curada |
| Inglês técnico (ler doc, ler erro, escrever) | trilha `technical-english` | ✅ 6 aulas curadas |
| Projeto por estágio (4.8) | `estagio-1/testes-com-pytest-e-o-projeto…` (Python); demais em aberto | 🟡 1 de 4 escrito |
| Avaliação como portão de CI (4.2) | Bloco 2, ainda não escrito | 🕒 planejado |
| Produção + segurança + CI/CD (4.1, 4.3, 4.4) | P0 do bloco de produção | 🕒 planejado |

Duas observações sobre a comparação com o roadmap de 12 módulos:

- **"Prompt engineering" e "Engenharia de software com IA"** eram as duas únicas
  lacunas reais de conteúdo que ele apontava — as duas viraram aula nesta rodada.
- **"Machine Learning do Zero"** não entrou na trilha de IA de propósito: a trilha
  de Ciência de Dados já cobre ML com profundidade, e duplicar inflaria a trilha
  sem ensinar nada novo. A ponte ("quando usar classificador clássico em vez de
  LLM") cabe como uma seção, não como uma aula.
- **Python** deixou de ser um tópico solto e virou estágio próprio (9 aulas, na
  ordem de aprendizado): o roadmap do curso analisado ensina Python de verdade,
  e a trilha antes só tinha duas aulas de "Python moderno" que assumiam base.
