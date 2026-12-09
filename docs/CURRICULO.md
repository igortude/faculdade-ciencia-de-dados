# Currículo da ADSU — por que a ordem é esta

Revisão de dezembro/2026. A grade anterior tinha 49 tópicos e começava com
Python "puro" por quatro módulos. Esta revisão reordena o curso em torno de
uma pergunta: **qual é o caminho mais curto entre "não sei programar" e
"consigo responder uma pergunta de negócio com dados"?**

## 1. Diagnóstico da grade anterior

| Problema | Consequência |
|---|---|
| O 1º semestre não tocava em dados: variáveis → listas → OOP → recursão → Big-O | Ele passaria ~10 aulas sem abrir um CSV. Zero recompensa visível, risco alto de desistir |
| OOP, pilhas/filas e Big-O vinham **antes** de Git e de arquivos | Ordem de curso de Computação, não de Ciência de Dados aplicada |
| SQL só no 2º semestre, módulo 3 | SQL é 37% das vagas da amostra e é o caminho mais rápido para responder uma pergunta real |
| Excel não existia na grade | 22% das vagas pedem Excel; e é a ponte natural para quem vem de outra área |
| Inglês não existia na grade | 50% das vagas pedem inglês — a competência de maior alavancagem e menor custo |
| Matemática em bloco (geometria + álgebra + probabilidade + estatística no mesmo módulo) | O clássico "semestre de matemática" que faz gente desistir. E probabilidade vinha antes de estatística descritiva |
| Estatística descritiva depois de probabilidade | Ordem invertida: primeiro se descreve o dado, depois se modela o acaso |
| Nenhum projeto ou entrega por fase | Sem portfólio — e para quem está em transição de carreira, portfólio é o currículo |
| `TRILHA_PESSOAL` no mentor dizia Python → SQL → Pandas → Estatística → ML, mas a grade dizia Python → Pandas → Matemática → SQL → ML | O mentor recebia duas ordens contraditórias e guiava de forma inconsistente |

## 2. Princípios da nova ordem

1. **Produtividade primeiro.** Em ~10 aulas ele já lê um CSV, limpa, calcula
   estatística descritiva e faz um gráfico.
2. **Matemática just-in-time.** Vetores entram junto com NumPy; derivadas
   entram junto com otimização; probabilidade entra junto com inferência.
   Nunca como bloco isolado.
3. **Mercado primeiro no 1º ano.** Python, Excel, SQL, Git, inglês técnico e
   estatística descritiva antes de OOP, recursão, SVM ou Big Data.
4. **Espiral, não linha reta.** Pandas → SQL → ML revisitam os mesmos
   conceitos com profundidade crescente.
5. **Cada semestre termina em um entregável.** Quatro projetos, sendo três
   ancorados em um caso de churn — o mesmo problema, resolvido cada vez
   melhor.

## 3. Estrutura nova

| Semestre | Identidade | Entrega |
|---|---|---|
| 1 | Analista funcional: dados brutos → número + gráfico | Projeto 1 — Do CSV ao insight |
| 2 | Analista que decide: pandas profundo, inferência, matemática aplicada | Projeto 2 — Hipótese + dashboard |
| 3 | ML que resolve problema: um modelo a fundo antes da amplitude | Projeto 3 — Churn ponta a ponta |
| 4 | Escala, IA moderna e empregabilidade | Projeto final — Portfólio |

Mudanças pontuais que mais importam:

- **SQL subiu do 2º semestre para o 1º** (módulo 4).
- **Excel entrou no 1º semestre**, imediatamente antes de Pandas.
- **Git subiu para a aula 6** — todo projeto seguinte já nasce versionado.
- **Inglês técnico entrou como tópico** no 1º semestre.
- **Estatística descritiva subiu** para o 1º semestre; inferência ficou no 2º,
  depois de amostragem.
- **Projeto por semestre** entrou como tópico explícito no fim de cada um.
- **IA generativa (LLM, RAG, uso responsável) entrou** no 4º semestre — 22% das
  vagas já pedem.

## 4. O que saiu da trilha principal (e por quê)

Não foi deletado do conhecimento do mentor — ele continua especialista nisso e
ensina sob demanda. Só deixou de ser obrigatório na ordem:

| Tópico | Motivo |
|---|---|
| Pilhas, filas e recursão | Não aparecem no dia a dia de análise de dados; voltam se ele for para entrevista de Big Tech |
| Big-O como tópico próprio | Virou "Performance e Complexidade", no 2º semestre, dentro de NumPy — onde tem uso prático |
| SVM | Baixa frequência em vagas de entrada; entra sob demanda |
| MongoDB/Redis, Spark, Airflow | São engenharia de dados; ficaram no 4º semestre como introdução, não como núcleo |
| Geometria analítica | Absorvida em "Álgebra Linear para Dados" |
| TensorFlow/Keras | Trocado por PyTorch, que é o padrão atual de mercado e de pesquisa |

## 5. Fontes usadas na revisão

- **OSSU Data Science** (<https://github.com/ossu/data-science>) — currículo
  aberto baseado no *Curriculum Guidelines for Undergraduate Programs in Data
  Science* (AMSTAT). Ordem por tópicos: introdução → programação → estruturas
  e algoritmos → bancos de dados → cálculo → álgebra linear → estatística e
  probabilidade → ferramentas → ML → projeto final. Usado para conferir
  cobertura, **não** para copiar a ordem (a ordem do OSSU é de graduação
  presencial, com matemática como pré-requisito em bloco).
- **Microsoft Data Science for Beginners**
  (<https://github.com/microsoft/Data-Science-For-Beginners>) — 20 aulas
  project-based. Ordem: definição → ética → dados → estatística e
  probabilidade → **SQL** → NoSQL → **Python/Pandas** → preparação de dados →
  visualização (5 aulas) → ciclo de vida → comunicação → nuvem. Confirma duas
  decisões desta revisão: SQL antes de Pandas e visualização antes de ML.
- **roadmap.sh — AI & Data Scientist 2026**
  (<https://roadmap.sh/ai-data-scientist>) — usado para conferir cobertura do
  que o mercado espera em 2026, não para definir ordem.
- **Amostra de vagas do mercado brasileiro**: Python 52% ·
  Inglês 50% · SQL 37% · Excel 22% · ML 22% · IA generativa/LLM 22% ·
  ETL/Git 17%. É o dado que mais pesou: é o mercado real, não o
  genérico.

## 6. Primeira semana (o "primeiro dia de aula")

| Dia | O que acontece | O que ele consegue ao final |
|---|---|---|
| 1 | Diagnóstico de 1 minuto (uma função) | O mentor calibra o ponto de partida real |
| 1–2 | Funções, módulos e escopo | Escreve uma função sozinho, sem copiar |
| 2–3 | Leitura de erro e depuração | Entende uma mensagem de erro em vez de pedir ajuda à IA |
| 3 | Terminal e Git | Cria o repositório do curso e faz o primeiro commit |
| 4 | Arquivos CSV/JSON | Abre um arquivo real e conta linhas/colunas |
| 5 | Excel e planilhas | Faz uma tabela dinâmica — e entende o que o Pandas fará depois |
| 6 | Do Excel ao Pandas | Primeiro DataFrame carregado do próprio CSV |
| 7 | Estatística descritiva | Responde "qual a média, a mediana e onde estão os outliers?" |

Ao final da primeira semana ele tem: um repositório no GitHub, um CSV aberto
por código, um DataFrame e um número que responde a uma pergunta.

## 7. Como reverter

A grade é um dicionário em `app/services/lesson_generator.py`
(`SUGGESTED_TOPICS`). A trilha resumida que o mentor lê está em
`app/services/mentor_context.py` (`TRILHA_PESSOAL`). As duas precisam andar
juntas — se uma mudar sem a outra, o mentor volta a dar orientação
contraditória.
