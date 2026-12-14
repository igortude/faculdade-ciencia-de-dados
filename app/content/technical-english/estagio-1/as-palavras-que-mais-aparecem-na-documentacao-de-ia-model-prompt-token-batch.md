## 🎯 Objetivo da Aula

Ao final desta aula você vai reconhecer — sem traduzir — as palavras que mais aparecem na documentação de IA: **model, prompt, token, batch** (e as vizinhas: context window, inference, fine-tuning). Vai saber também que a mesma palavra muda de sentido conforme a frase, e que é isso que confunde.

## 💡 Conceito Intuitivo

Pense numa cozinha.

**Fornada** quer dizer duas coisas: o ato de assar e a quantidade que cabe no forno. Se o chef diz "wait for the next batch", ele não está pedindo para você assar: está dizendo para esperar a próxima leva.

Em IA acontece igual. `Model` é o cérebro treinado; `batch` é a leva de pedidos que vai junto. `Token` é o pedaço de texto — não é senha, não é moeda. A palavra não tem um significado único: **a frase decide**.

## 📚 Explicação Técnica

### As quatro palavras-base

**Model** — o modelo treinado que recebe texto e devolve texto.
`The model returns a response.` → *O modelo devolve uma resposta.*
Cuidado: "model" também aparece como verbo ("to model data" = modelar dados). Na doc de IA, quase sempre é o substantivo.

**Prompt** — o texto que você envia ao modelo.
`Send the prompt to the model.` → *Envie o prompt ao modelo.*
`System prompt` = instrução fixa que define o comportamento; `user prompt` = a mensagem do usuário.

**Token** — pedaço de texto (parte de uma palavra, uma palavra, um sinal).
`The input is limited to 8,000 tokens.` → *A entrada é limitada a 8.000 tokens.*
Não é senha e não é moeda: é a unidade que o modelo conta. Custo e limite são medidos em tokens.

**Batch** — leva de pedidos processados juntos.
`Send requests in batches of 10.` → *Envie os pedidos em lotes de 10.*
`Batch size` = quantos itens por leva. `Batch API` = desconto por enviar depois, em lote.

### As vizinhas que aparecem em toda doc

- **Context window** — quanto texto o modelo consegue "segurar" de uma vez, contando entrada e saída.
  `The context window is 128k tokens.` → *A janela de contexto é de 128 mil tokens.*
- **Inference** — o ato de usar o modelo (gerar resposta). Não é treinar.
  `Inference costs less than fine-tuning.` → *Inferência custa menos que ajuste fino.*
- **Fine-tuning** — treinar de novo um modelo já pronto com os seus exemplos.
- **Embedding** — lista de números que representa o significado de um texto; é o que permite buscar por semelhança.
- **Completion** — a resposta gerada (o que "completa" o prompt). Em APIs novas virou `response`.

### Por que a mesma frase engana

`Run a batch` → *rode um lote* (processar vários pedidos juntos).
`Batch size 32` → *tamanho do lote 32* (quantos por vez).
`The model was trained in batches` → *o modelo foi treinado em lotes* (etapas de treino).

Três sentidos, uma palavra. O que decide é o verbo e o número ao lado.

### 🧾 Glossário do módulo

- **Model:** modelo treinado que gera respostas.
- **Prompt:** texto enviado ao modelo.
- **Token:** pedaço de texto contado pelo modelo.
- **Batch:** lote de pedidos processados juntos.
- **Context window:** limite de texto que cabe de uma vez.
- **Inference:** usar o modelo para gerar resposta.
- **Fine-tuning:** treinar de novo um modelo pronto com exemplos seus.
- **Completion / response:** a resposta gerada.

## 💻 Código Comentado

Um trecho de configuração em inglês, como aparece na doc, com a leitura ao lado:

```python
# TRECHO DE DOC / CONFIG (inglês)
client = Client(
    model="model-large",          # qual modelo responde
    max_tokens=500,               # limite da RESPOSTA, em tokens
    temperature=0.2,              # 0 = previsível, 1 = criativo
)

response = client.generate(
    prompt="Summarize this text.",  # o que você pede
    batch_size=8,                   # quantos pedidos por leva
)
print(response.text)                # a resposta (completion) em texto
```

```text
# A LEITURA, EM PORTUGUÊS
- Escolhi o modelo `model-large`.
- A resposta pode ter no máximo 500 tokens (não é o tamanho do meu texto).
- Temperature 0.2 deixa a resposta mais previsível.
- Estou enviando 8 pedidos por lote.
- `response.text` é o texto final.
```

Repare: `max_tokens` limita a **saída**, não a entrada. Essa é a confusão mais comum de quem está começando.

## 📤 Output Esperado

Ao ler um bloco de configuração como esse, você deve conseguir dizer:

```text
Qual modelo?          -> model-large
Quanto cabe na saída? -> 500 tokens
Quanto de criatividade? -> baixa (0.2)
Quantos por lote?     -> 8
```

Se você confundiu `max_tokens` com o tamanho do texto de entrada, releia: a palavra é `max` + `tokens`, e o contexto é a resposta.

## 🧪 Exercício Guiado

Complete as frases **em inglês**, usando a palavra certa (model, prompt, token, batch):

1. `The ____ returns a response.` (quem responde?)
2. `Send your question as a ____.` (o texto que você envia)
3. `The input is limited to 8,000 ____.` (unidade de texto)
4. `Process the requests in a ____ of 10.` (leva)

Depois, escreva em português uma frase explicando por que `max_tokens` não limita o seu texto de entrada.

## 🏆 Exercício Independente

Abra a documentação de uma API de modelo (OpenAI, Anthropic, Gemini ou a que você tiver acesso) e procure a página de **parâmetros** de geração. Preencha:

- **Parâmetro:** (nome em inglês)
- **O que ele controla:** (uma linha, em português)
- **Valor padrão:** (default)
- **Uma frase de exemplo da doc, copiada em inglês:** (com a tradução ao lado)

Faça isso para **três** parâmetros diferentes. Critério de sucesso: nenhum dos três pode ser `max_tokens` — quero que você encontre os outros (`temperature`, `top_p`, `stop`, `frequency_penalty`...).

## 🔄 Revisão Rápida

- **Lembre** que `token` é pedaço de texto, não senha nem moeda.
- **Distinga** `prompt` (entrada) de `completion`/`response` (saída).
- **Use** `batch` como "leva": `batch size` é quantos por leva.
- **Saiba** que `context window` conta entrada + saída.
- **Não confunda** `inference` (usar o modelo) com `fine-tuning` (treinar de novo).

### 🃏 Flashcards

- **P: O que é um token?** R: Um pedaço de texto que o modelo conta; limite e custo são medidos nele.
- **P: `max_tokens` limita o quê?** R: O tamanho da resposta gerada, não o texto de entrada.
- **P: O que é a context window?** R: A quantidade de texto que o modelo consegue considerar de uma vez.
- **P: `inference` é treinar o modelo?** R: Não; é usar o modelo para gerar resposta.

## ➡️ Próximo Passo

Você já reconhece o vocabulário que se repete. Agora o momento em que ele mais importa: quando algo quebra. Na próxima aula: como ler uma mensagem de erro em inglês começando pela **última linha** — e não pela primeira.
