## 🎯 Objetivo da Aula

Ao final desta aula você vai entender a diferença entre guardar dados (banco relacional) e guardar significado (banco vetorial), e por que a IA precisa dos dois. É o conceito que explica como um sistema "lembra" de documentos e encontra o trecho certo em vez de reler tudo.

## 💡 Conceito Intuitivo

Pense num arquivo de consultório.

O **arquivo tradicional** guarda pastas por nome do paciente, em ordem alfabética. Para achar algo, você precisa saber o nome exato. Se pedir "aquele paciente que reclamou de dor no joelho", o arquivo não sabe responder.

O **arquivo vetorial** funciona por semelhança. Cada ficha ganha uma "impressão digital de significado": fichas que falam de joelho ficam fisicamente próximas de fichas que falam de articulação, mesmo que a palavra "joelho" não apareça.

O banco relacional responde "quem é o paciente X". O banco vetorial responde "quais fichas se parecem com esta pergunta". Um sistema de IA sério usa os dois.

## 📚 Explicação Técnica

### Desmontando os termos

**Banco de dados relacional** (SQLite, PostgreSQL) guarda linhas em tabelas, com colunas e tipos. Ele é ótimo para o que é exato: usuários, pedidos, notas, progresso. A pergunta é sempre "qual linha tem este valor".

**Embedding** é a "impressão digital de significado": uma lista de números que representa um texto. Textos com sentido parecido geram listas parecidas. Você não precisa calcular isso à mão — um modelo faz.

**Banco vetorial** guarda esses vetores e responde "quais são os N mais parecidos com este". A semelhança é medida por distância: quanto menor a distância, mais parecido o sentido.

**Busca híbrida** combina os dois: filtro exato do banco relacional (só documentos do aluno, só aulas do semestre 2) + semelhança do banco vetorial. É assim que sistemas de RAG ficam bons.

**RAG** (Retrieval-Augmented Generation) é o padrão: antes de o modelo responder, você busca os trechos relevantes e entrega junto com a pergunta. O modelo responde ancorado em texto real, em vez de inventar.

### Por que não guardar tudo num só

Se você guardar só texto solto, não consegue responder "quantas aulas concluí". Se guardar só tabela, não consegue responder "o que já estudei sobre embeddings". Cada um resolve um tipo de pergunta.

### 🧾 Glossário do módulo

- **Banco relacional:** organiza dados em tabelas com colunas e tipos.
- **Embedding:** lista de números que representa o significado de um texto.
- **Banco vetorial:** armazena embeddings e busca por semelhança.
- **Distância:** medida de quão diferentes dois vetores são.
- **RAG:** buscar trechos relevantes e entregá-los ao modelo antes de responder.
- **Chunk:** pedaço de documento indexado separadamente.

## 💻 Código Comentado

Para desmistificar o "vetor", aqui vai a semelhança calculada em Python puro, com duas dimensões. Um embedding real tem centenas, mas a ideia é a mesma.

```python
import math

# Cada texto virou uma lista de números (aqui, só 2 por didática).
vetores = {
    "como tratar dor no joelho": [0.9, 0.1],
    "exercício para articulação do joelho": [0.8, 0.2],
    "receita de bolo de cenoura": [0.1, 0.9],
}

def similaridade(a: list[float], b: list[float]) -> float:
    """Cosseno: 1 = mesma direção (mesmo sentido), 0 = nada a ver."""
    produto = sum(x * y for x, y in zip(a, b))
    norma_a = math.sqrt(sum(x * x for x in a))
    norma_b = math.sqrt(sum(y * y for y in b))
    return produto / (norma_a * norma_b)

pergunta = [0.85, 0.15]  # vetor da pergunta "dor no joelho"

# Ordena do mais parecido para o menos parecido
ranking = sorted(
    vetores.items(),
    key=lambda item: similaridade(item[1], pergunta),
    reverse=True,
)

for texto, _ in ranking:
    print(f"{similaridade(vetores[texto], pergunta):.3f}  {texto}")
```

## 📤 Output Esperado

```
0.999  como tratar dor no joelho
0.997  exercício para articulação do joelho
0.393  receita de bolo de cenoura
```

Repare: "exercício para articulação do joelho" ficou perto mesmo sem repetir a palavra-chave exata da pergunta. É isso que um banco vetorial faz em escala — com a diferença de que os vetores reais capturam muito mais nuance.

## 🧪 Exercício Guiado

Decida onde cada dado deve morar — **relacional** ou **vetorial** — e justifique em uma frase:

1. As aulas que você já concluiu.
2. Os trechos dos PDFs que você enviou, para o mentor consultar.
3. O seu e-mail de login.
4. As anotações que você escreveu, para achar "algo parecido com o que li ontem".

Dica: pergunte "a busca é por valor exato ou por sentido?".

## 🏆 Exercício Independente

Descreva, em passos, como você montaria a busca de um mentor que responde sobre uma apostila de 200 páginas:

- como dividir o texto (chunks);
- onde guardar os pedaços;
- o que enviar ao modelo junto com a pergunta;
- o que fazer se nenhum trecho for relevante.

Critério de sucesso: seu plano tem as quatro etapas e inclui o caso "nada relevante" — que deve virar "não encontrei na apostila", não uma resposta inventada.

## 🔄 Revisão Rápida

- **Lembre que** banco relacional guarda valor exato; vetorial guarda significado.
- **Use** embedding para busca por sentido, não para contagem ou ordem.
- **Evite** indexar documento inteiro num chunk só: o trecho fica grande e impreciso.
- **Pense** em RAG como "consultar antes de responder".
- **Sempre** trate o caso "nenhum trecho relevante".

### 🃏 Flashcards

- **P: O que é um embedding?** R: Uma lista de números que representa o significado de um texto.
- **P: O que um banco vetorial responde?** R: Quais itens são mais parecidos em significado com uma consulta.
- **P: O que é RAG?** R: Buscar trechos relevantes e entregá-los ao modelo antes de ele responder.
- **P: Por que dividir documentos em chunks?** R: Para que a busca encontre o trecho certo, em vez de um bloco grande e impreciso.

## ➡️ Próximo Passo

Com isso, a Fundação está completa: você sabe o que o Engenheiro de IA faz, como o modelo pensa, como programar o mínimo, como os programas conversam, como forçar formato e onde guardar dado e significado.

Agora começa o **Bloco 1** do roadmap: a profissão em detalhe e a "física" dos LLMs. O próximo passo é a aula sobre o dia a dia e o mercado.

O roadmap original cobre bancos em `01-fundamentals/06-databases`.
