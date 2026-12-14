## 🎯 Objetivo da Aula

Ao final desta aula você vai entender, sem matemática, como um LLM produz texto: por que ele corta palavras em pedaços (tokens), por que "esquece" o começo da conversa (contexto) e por que inventa coisas com confiança (alucinação). Esses três conceitos explicam quase todo comportamento estranho que você já viu numa IA.

## 💡 Conceito Intuitivo

Imagine um jogo de completar frase, daqueles de criança: "Era uma vez um castelo..." — e você tem que dizer a próxima palavra.

Um LLM é isso, em escala industrial. Ele leu tanto texto que aprendeu quais palavras costumam vir depois de quais. Quando você escreve "O céu é", ele calcula: "azul" tem 80% de chance, "cinza" 12%, "de" 5%... e escolhe uma. Depois escolhe a próxima palavra, e a próxima, até formar um parágrafo.

Nenhum momento ele "pensou" no sentido do que disse. Ele só foi completando. É por isso que ele acerta tanto em texto comum (onde os padrões são fortes) e erra em coisas raras — e é exatamente aí que ele inventa.

## 📚 Explicação Técnica

### Desmontando os termos

**Token** é a unidade de texto que o modelo enxerga. Não é palavra nem letra: é um pedaço. "cachorro" pode ser 1 token; "inconstitucionalmente" pode virar 4. Números são imprevisíveis: "9.11" pode virar `9`, `.`, `11`, e é por isso que o modelo erra conta simples sem uma calculadora.

Três consequências práticas:

1. **Custo:** você paga por token, entrada e saída. Texto longo = conta maior.
2. **Limite:** a **janela de contexto** é o máximo de tokens que cabem de uma vez. O que não cabe não existe para o modelo.
3. **Cegueira:** o modelo vê tokens, não letras. Perguntar "quantos R tem strawberry?" pode confundir, porque ele não vê as letras soltas.

**Janela de contexto** é a memória de curto prazo. Pense numa mesa: cabe o que cabe. Se a conversa cresce, o começo cai da mesa. Isso tem nome: *lost in the middle* — o modelo lembra melhor do começo e do fim do texto e pior do meio.

**Alucinação** é quando o modelo completa com algo plausível, mas falso. Não é mentira planejada: é o jogo de completar funcionando bem demais num assunto que ele não conhece. Ele não tem um botão de "não sei".

**Temperatura** controla o quanto ele arrisca. Perto de 0, escolhe sempre a palavra mais provável (bom para código e JSON). Perto de 1, aceita palavras menos óbvias (bom para criatividade, ruim para precisão).

### 🧾 Glossário do módulo

- **Token:** pedaço de texto; unidade que o modelo lê e cobra.
- **Janela de contexto:** quantidade máxima de tokens que o modelo consegue considerar de uma vez.
- **Alucinação:** resposta inventada, mas escrita com confiança.
- **Temperatura:** parâmetro que controla o quanto a resposta arrisca variar.
- **Autoregressivo:** gera um token por vez, usando os anteriores como base.
- **Prompt:** o texto de entrada que você envia ao modelo.

## 💻 Código Comentado

Este exemplo mostra, em Python puro, a ideia de "escolher o próximo token conforme a probabilidade".

```python
import random

# O modelo guarda, para cada contexto, uma lista de próximos tokens com pesos.
# Aqui fingimos que já sabemos: depois de "O céu é", o que costuma vir?
probabilidades = {"azul": 0.70, "cinza": 0.20, "nublado": 0.10}

def escolher_proximo_token(tabela, temperatura=0.7):
    # Temperatura baixa "achata" menos: o favorito domina.
    # Temperatura alta "achata" mais: os outros ganham chance.
    pesos = {t: p ** (1 / max(temperatura, 0.01)) for t, p in tabela.items()}
    total = sum(pesos.values())
    sorteio = random.uniform(0, total)
    acumulado = 0
    for token, peso in pesos.items():
        acumulado += peso
        if sorteio <= acumulado:
            return token
    return list(tabela)[-1]

# Rode várias vezes para ver a variação
for _ in range(5):
    print("O céu é", escolher_proximo_token(probabilidades, temperatura=0.7))
```

## 📤 Output Esperado

```
O céu é azul
O céu é azul
O céu é cinza
O céu é azul
O céu é nublado
```

A palavra "azul" aparece mais, mas não sempre. Troque `temperatura=0.7` por `0.1` e ela aparecerá quase todas as vezes. Troque por `1.5` e a variação aumenta. É esse botão que você gira quando quer consistência ou criatividade.

## 🧪 Exercício Guiado

Responda às três perguntas, uma frase cada:

1. Por que um texto em português costuma gastar **mais tokens** que o mesmo texto em inglês?
2. Se uma conversa longa "esquece" o começo, qual é a solução prática ao construir um sistema?
3. Por que temperatura 0 é a escolha certa para gerar JSON e errada para escrever poesia?

Dica para a 3: pense no que "arriscar" significa para um dado que precisa ser lido por um programa.

## 🏆 Exercício Independente

Pegue um parágrafo seu (de qualquer texto) e faça duas estimativas:

- Conte as palavras.
- Estime os tokens com a regra "1 palavra ≈ 1,3 token em inglês; em português, mais".

Depois responda: se sua janela de contexto fosse de 8.000 tokens e você colasse 20 páginas de apostila, caberia tudo? Se não, o que você faria para o modelo não perder a parte importante?

Critério de sucesso: sua resposta propõe dividir o material em partes ou buscar só os trechos relevantes — e não "aumentar a temperatura".

## 🔄 Revisão Rápida

- **Lembre que** o modelo completa tokens por probabilidade; ele não "pensa" no significado.
- **Use** temperatura baixa para precisão e alta para criatividade.
- **Evite** confiar em conta ou fato específico sem conferência: tokenização e alucinação explicam os erros.
- **Pense** em contexto como uma mesa: só cabe o que cabe.
- **Saiba** que "não sei" não é uma resposta natural para o modelo — você precisa construir isso.

### 🃏 Flashcards

- **P: O que é um token?** R: Um pedaço de texto, unidade que o modelo lê e cobra.
- **P: O que é alucinação?** R: Uma resposta plausível e falsa, dita com confiança.
- **P: Para que serve a temperatura?** R: Controlar o quanto a escolha dos tokens arrisca variar.
- **P: O que é a janela de contexto?** R: O máximo de tokens que o modelo considera de uma vez.

## ➡️ Próximo Passo

Você já sabe como o modelo "pensa". O próximo passo é a ferramenta com que você vai conversar com ele: Python. Na próxima aula, ambiente, tipos e organização de código — sem virar programador profissional, só o suficiente para montar um sistema de IA.

Se quiser o mergulho técnico, o roadmap original cobre isso em `01-fundamentals/02-llm-fundamentals` (assume vocabulário de engenharia).
