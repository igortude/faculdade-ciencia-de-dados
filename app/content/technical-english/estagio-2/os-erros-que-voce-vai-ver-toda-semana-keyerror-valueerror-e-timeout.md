## 🎯 Objetivo da Aula

Ao final desta aula você vai reconhecer, pela mensagem em inglês, o que cada erro está pedindo: **KeyError** (a chave não existe), **ValueError** (o valor tem o tipo certo, mas o conteúdo não serve) e **Timeout** (ninguém respondeu a tempo). E vai saber qual é a primeira pergunta a fazer em cada caso.

## 💡 Conceito Intuitivo

Três portas, três placas:

- **KeyError** — você chegou na portaria e pediu "apartamento do João". O prédio existe, o João talvez exista, mas **não tem essa caixa de correio**. O problema é o nome que você usou.
- **ValueError** — você entregou uma carta no formato certo, mas o endereço está escrito "rua dos números, número abc". O envelope está certo; o **conteúdo** não serve.
- **Timeout** — você tocou o interfone e ninguém atendeu. Não é que a casa não exista: é que **demorou demais** para responder.

## 📚 Explicação Técnica

### KeyError — a chave não existe

```text
KeyError: 'email'
```

→ *Erro de chave: 'email' não existe.*

Significa: você pediu a chave `'email'` num dicionário que não a tem.

```python
usuario = {"nome": "Ana"}
usuario["email"]        # KeyError: 'email'
usuario.get("email")    # None (sem erro)
```

O que a mensagem **não** diz: por que a chave não está lá. Pode ser que o dado veio de uma API com outro nome (`mail`, `email_address`), ou que você esqueceu de preencher.

Primeira pergunta: **"eu confirmei que essa chave existe antes de buscar?"**

### ValueError — o valor não serve

```text
ValueError: invalid literal for int() with base 10: 'abc'
```

→ *Erro de valor: texto inválido para `int()` na base 10: 'abc'.*

Significa: `int()` recebeu `'abc'` e não consegue transformar isso em número. O tipo está certo (é texto), o **conteúdo** não serve.

```python
int("42")     # 42
int("abc")    # ValueError
```

Variações comuns:

- `not enough values to unpack` → você esperava mais itens do que vieram.
- `could not convert string to float` → veio texto onde se esperava número.
- `x must be positive` → o valor está fora do que a função aceita.

Mais duas, traduzidas:

- `invalid literal for int()` → *texto inválido para converter em inteiro.*
- `substring not found` → *o trecho procurado não foi encontrado.*

Primeira pergunta: **"de onde veio esse valor e o que exatamente ele contém?"**

### Timeout — ninguém respondeu a tempo

```text
TimeoutError: The request timed out after 30 seconds.
```

→ *Erro de tempo esgotado: o pedido expirou depois de 30 segundos.*

Significa: o pedido foi enviado e a resposta não chegou dentro do prazo. **Não** significa que o pedido estava errado.

```python
try:
    resposta = cliente.post(url, timeout=30)
except TimeoutError:
    ...  # tentar de novo, com espera, ou avisar o usuário
```

Variações: `Read timed out` (conectou, mas a resposta demorou), `Connection timed out` (nem conectou), `429 Too Many Requests` (não é timeout: é limite de uso).

Primeira pergunta: **"o serviço está lento, ou eu estou pedindo demais?"**

### A tabela de decisão

| Erro | O que está errado | Primeira ação |
|---|---|---|
| `KeyError` | a chave pedida não existe | listar as chaves / usar `.get()` |
| `ValueError` | o valor não serve para a operação | imprimir o valor antes de converter |
| `Timeout` | a resposta não chegou a tempo | tentar de novo com espera; checar limite de uso |

### 🧾 Glossário do módulo

- **KeyError:** a chave pedida não existe no dicionário.
- **ValueError:** o valor existe, mas não serve para a operação.
- **Timeout:** o tempo de espera acabou.
- **Request:** pedido enviado a um serviço.
- **Retry:** tentar de novo.
- **Rate limit:** limite de pedidos por período (não é timeout).

## 💻 Código Comentado

Os três erros, um por vez, com a leitura ao lado:

```python
# 1) KeyError: a chave não existe
usuario = {"nome": "Ana"}
try:
    email = usuario["email"]        # KeyError: 'email'
except KeyError as erro:
    print("Faltou a chave:", erro)  # mostra 'email'

# 2) ValueError: o texto não vira número
entrada = "abc"
try:
    numero = int(entrada)           # ValueError: invalid literal ...
except ValueError:
    print("Não é número:", entrada)

# 3) Timeout: o serviço não respondeu a tempo
import urllib.request
try:
    with urllib.request.urlopen("https://exemplo.com", timeout=5) as r:
        print(r.status)             # 200 se responder em até 5 s
except TimeoutError:
    print("Demorou mais de 5 segundos: tentar de novo depois")
```

## 📤 Output Esperado

Rodando o bloco acima:

```text
Faltou a chave: 'email'
Não é número: abc
Demorou mais de 5 segundos: tentar de novo depois
```

Cada linha é a **tradução da mensagem em ação**: o código não só mostra o erro, ele diz o que fazer com ele.

## 🧪 Exercício Guiado

Classifique cada mensagem em **KeyError**, **ValueError** ou **Timeout** e escreva a primeira ação (em português):

1. `KeyError: 'user_id'`
2. `ValueError: could not convert string to float: '1,5'`
3. `TimeoutError: Read timed out. (read timeout=10)`
4. `ValueError: x must be positive`

Dica: em (2), o problema é a **vírgula** — em Python o decimal usa ponto.

## 🏆 Exercício Independente

Escolha um erro real (o seu ou um da lista acima) e escreva **em inglês** uma frase curta de diagnóstico, no formato:

```text
The request failed because ...
The value ... could not be converted because ...
The key ... is missing because ...
```

Critério de sucesso: a frase identifica o **tipo** do problema e a **causa provável** — sem copiar a mensagem do Python. Ortografia não é o foco; clareza é.

## 🔄 Revisão Rápida

- **KeyError** = a chave não existe; confira as chaves antes.
- **ValueError** = o valor não serve; imprima o valor antes de converter.
- **Timeout** = demorou demais; tente de novo com espera e verifique limites.
- **Distinga** `429` (limite de uso) de timeout (ninguém respondeu).
- **Escreva** o diagnóstico em uma frase antes de corrigir.

### 🃏 Flashcards

- **P: O que significa KeyError?** R: A chave pedida não existe no dicionário.
- **P: Qual é a diferença entre ValueError e KeyError?** R: No ValueError o valor existe mas não serve; no KeyError a chave nem está lá.
- **P: Timeout significa que o pedido estava errado?** R: Não; significa que a resposta não chegou dentro do prazo.
- **P: `429` é timeout?** R: Não; é limite de pedidos por período.

## ➡️ Próximo Passo

Você já lê o erro e sabe o que ele pede. Agora o lado de quem escreve: na próxima aula, montar um prompt em inglês com contexto, tarefa e formato — de um jeito que o modelo (e um humano) entenda de primeira.
