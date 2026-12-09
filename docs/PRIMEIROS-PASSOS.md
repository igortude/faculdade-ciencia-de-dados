# Primeiros passos — o guia do dia 1

Este documento é o conteúdo do guia que abre sozinho no primeiro contato com a
ADSU. Ele existe para que você não precise decidir nada antes de começar.

## O ponto de partida

A ADSU não é curso em vídeo. É um professor particular que conhece a grade
inteira, o seu perfil e o que você já errou. Ele não entrega a resposta: ele te
faz tentar.

O progresso começa em **0 de 61 aulas**, 0 cartões, sequência 0. Isso é
proposital.

## O objetivo

Não é o certificado. É a vaga.

Amostra de vagas do mercado:

| Competência | Presença nas vagas |
|---|---|
| Python | 52% |
| Inglês | 50% |
| SQL | 37% |
| Excel | 22% |
| Machine Learning | 22% |
| GenAI / LLM | 22% |
| Git / ETL | 17% |

Amostra pequena e enviesada — mas é a realidade do mercado, e a ordem bate com OSSU,
Microsoft Data Science for Beginners e roadmap.sh.

## Como uma aula funciona

1. O mentor propõe **um exercício** antes de explicar tudo.
2. Você tenta — errado, incompleto ou "não sei".
3. Na 1ª tentativa ele dá uma **dica**. A solução só aparece na 2ª.
4. Você conclui a aula e o conceito entra na **revisão espaçada**.

> Regra: 1ª tentativa → dica. 2ª tentativa → solução explicada. Nunca antes.

## Rotina diária (45 min)

| Tempo | O quê |
|---|---|
| 5 min | **Revisões** — cartões do dia |
| 25 min | **Aula** — um tópico, sem pular |
| 10 min | **Exercício** — digitar, errar, corrigir |
| 5 min | **Registro** — nota no Acervo com suas palavras |

61 aulas, uma por dia útil ≈ **3 meses de base**. A profundidade vem dos
4 projetos, não do número de tópicos.

Dia corrido? Faça 10 minutos. Sequência quebrada custa mais caro que aula curta.

## As salas

- **Dashboard** — progresso, sequência e próxima aula.
- **Aulas** — aula completa em 9 seções sobre um tópico.
- **Acervo** — seu PDF, URL ou trecho vira fonte do mentor.
- **Exercícios** — prática com dica e correção semântica.
- **Revisões** — cartões FSRS no dia certo de esquecer.
- **Projetos** — o que vira link no currículo.
- **Roadmap** — a grade dos 4 semestres.
- **Mentor IA** — dúvidas fora da aula, com contexto do curso.

## Acervo: ensine o modelo com o seu material

PDF, URL ou texto colado entram no Acervo. Antes de responder, o mentor consulta
esse material e cita a fonte. Não treina o modelo: dá a ele uma biblioteca.

## A regra que decide

- Peça **dica**, não solução: "me dá só a primeira pista".
- **Escreva antes de perguntar.** Código errado ensina mais que resposta certa.
- **Todo erro vira revisão.**

## Os 4 projetos (o que vai na entrevista)

1. **Do CSV ao insight** — ler, limpar e responder 3 perguntas (1º semestre).
2. **Dashboard público** — um painel com link (2º semestre).
3. **Churn de Clientes** — o projeto âncora, refeito à mão (3º semestre).
4. **LLM / RAG** — o diferencial que quase nenhum júnior tem (4º semestre).

Portfólio > certificado. Entrevistador pede link, não diploma.

## Plano de 90 dias

| Mês | Foco | Entrega |
|---|---|---|
| 1 | Python, arquivos/CSV, Excel, Git | primeiro projeto publicado |
| 2 | SQL, Pandas, estatística descritiva | dashboard com link |
| 3 | um modelo a fundo, currículo, LinkedIn | primeiras 20 aplicações |

Ritmo: 45 min/dia → júnior em 6 a 9 meses. 2h/dia → 3 a 4 meses. O que não
existe é esperar o curso acabar para começar a aplicar.

## Seu primeiro dia, agora

1. Abra o **Mentor IA** e mande: *"Vamos começar do começo. Iniciando o curso agora."*
2. Responda o exercício que ele propuser com o que você souber.
3. Se travar, escreva **"não sei"** — isso também é resposta.

A primeira aula é **"Variáveis, Tipos de Dados e Operações em Python"**.

## Os 5 erros que quebram o plano

1. Assistir aula sem digitar nada.
2. Pular o exercício "porque entendeu".
3. Pedir a solução antes da primeira tentativa.
4. Estudar 6 horas num dia e sumir por cinco.
5. Começar um projeto novo antes de terminar o atual.

## Zerar o progresso

O progresso já foi zerado uma vez. Se quiser repetir:

```bash
curl -X POST http://127.0.0.1:8000/api/student/reset \
  -H "Content-Type: application/json" \
  -d '{"confirm":"ZERAR"}'
```

Zera aulas concluídas, flashcards, sequência e aula atual. **Preserva** o perfil
pessoal, o portfólio de projetos e o Acervo.
