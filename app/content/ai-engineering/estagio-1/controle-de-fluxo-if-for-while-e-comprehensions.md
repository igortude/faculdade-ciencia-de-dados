## 🎯 Objetivo da Aula

Ao final desta aula você vai escrever as três estruturas de controle que resolvem quase todo problema: `if` (decidir), `for` (percorrer) e `while` (repetir até parar). Vai saber também quando uma **comprehension** deixa o código mais claro — e quando ela só deixa mais difícil de ler.

Isso importa porque a lógica de um sistema de IA é feita disso: "se a resposta veio vazia, tente de novo"; "para cada documento, gere um embedding"; "repita enquanto houver página".

## 💡 Conceito Intuitivo

Pense num **semáforo e numa esteira**.

O `if` é o semáforo: o fluxo segue por um caminho ou por outro, nunca pelos dois. O `for` é a esteira: cada caixa passa pela mesma estação, uma por vez, até acabar. O `while` é a esteira que só para quando o operador aperta o botão — e o perigo é justamente esquecer o botão (o loop infinito).

```text
if   -> escolhe UM caminho
for  -> percorre TODOS os itens de uma coleção
while -> repete enquanto a condição continuar verdadeira
```

## 📚 Explicação Técnica

### `if`: o caminho

```python
if resposta == "":
    print("resposta vazia")
elif "erro" in resposta.lower():
    print("a resposta menciona erro")
else:
    print("ok")
```

Condições comuns: `==`, `!=`, `>`, `<`, `>=`, `<=`, `in`, `not`, `and`, `or`. Cuidado com a diferença entre `=` (atribuir) e `==` (comparar).

**Truthiness**: no `if`, alguns valores contam como falsos sem você comparar:

```python
if lista:          # False se a lista estiver vazia
    ...
if texto:          # False se for ""
    ...
if valor is None:  # use "is None", não "== None"
    ...
```

Falsos: `0`, `0.0`, `""`, `[]`, `{}`, `set()`, `None`, `False`. Tudo o resto é verdadeiro.

### `for`: a esteira

```python
for mensagem in mensagens:
    print(mensagem["texto"])

for i, mensagem in enumerate(mensagens, start=1):
    print(i, mensagem["texto"])

for chave, valor in pedido.items():
    print(f"{chave}: {valor}")

for nome, idade in zip(nomes, idades):   # percorre duas listas juntas
    print(nome, idade)
```

`range` gera números: `range(3)` → 0, 1, 2. `enumerate` dá índice **e** item — não invente contador manual.

### `while`: até parar

```python
tentativas = 0
while tentativas < 3:
    if chamar_api():
        break          # sai do loop
    tentativas += 1    # sem esta linha, loop infinito
```

Use `while` quando você **não sabe quantas vezes** vai repetir. Se sabe, `for` é mais seguro. Todo `while` precisa de uma condição que um dia fica falsa.

### `break` e `continue`

- `break` sai do loop inteiro.
- `continue` pula para o próximo item.

```python
for m in mensagens:
    if m["id"] == 0:
        continue          # ignora inválida
    if m["texto"] == "PARAR":
        break             # encerra tudo
    processar(m)
```

### Comprehensions: o `for` que devolve valor

```python
# Sem comprehension
bugs = []
for m in mensagens:
    if "bug" in m["tags"]:
        bugs.append(m["id"])

# Com comprehension (mesma coisa, mais curto)
bugs = [m["id"] for m in mensagens if "bug" in m["tags"]]
```

Três formas:

```python
quadrados = [n * n for n in range(10)]              # lista
por_id = {m["id"]: m for m in mensagens}            # dicionário
tags = {tag for m in mensagens for tag in m["tags"]} # set
```

Regra de legibilidade: se a comprehension precisa de **duas condições** ou de um `if/else` aninhado, escreva o `for` normal. Clareza vence esperteza.

### 🧾 Glossário do módulo

- **Condição:** expressão que resulta em `True` ou `False`.
- **Truthiness:** o valor "conta como verdadeiro" dentro de um `if`.
- **Iterar:** percorrer item por item.
- **`enumerate`:** percorre dando índice e item juntos.
- **`zip`:** percorre duas sequências em paralelo.
- **`break` / `continue`:** sair do loop / pular para o próximo item.
- **Comprehension:** forma curta de montar lista, dicionário ou set a partir de um `for`.
- **Loop infinito:** repetição cuja condição nunca fica falsa.

## 💻 Código Comentado

Um validador de lote de mensagens — decisão, laço, filtro e resumo:

```python
mensagens = [
    {"id": 1, "texto": "não consigo entrar", "tags": ["login", "bug"]},
    {"id": 2, "texto": "", "tags": []},                       # inválida
    {"id": 3, "texto": "o app fecha sozinho", "tags": ["bug"]},
    {"id": 4, "texto": "como troco o e-mail?", "tags": ["conta"]},
]

validas = []
for m in mensagens:
    if not m["texto"].strip():        # truthiness: texto vazio é falso
        continue                      # pula sem quebrar o lote
    validas.append(m)

# Uma comprehension faz o mesmo que o bloco acima, quando cabe em uma linha.
com_bug = [m["id"] for m in validas if "bug" in m["tags"]]

# Contador com while: tenta processar até 3 vezes por mensagem.
for m in validas:
    tentativas = 0
    sucesso = False
    while tentativas < 3 and not sucesso:
        sucesso = processar(m)        # função fictícia
        tentativas += 1
    if not sucesso:
        print(f"desisti da mensagem {m['id']} após 3 tentativas")

print(f"válidas: {len(validas)} de {len(mensagens)}")
print(f"com bug: {com_bug}")
```

## 📤 Output Esperado

```text
válidas: 3 de 4
com bug: [1, 3]
```

A mensagem 2 foi ignorada sem interromper o lote (`continue`), e a 1 e a 3 entraram no filtro de bug. Se o `continue` fosse `break`, as mensagens seguintes sumiriam — é o tipo de erro que passa no teste feliz e falha no dado real.

## 🧪 Exercício Guiado

Com a lista `mensagens` acima:

1. Escreva um `if` que imprima "curta" para texto com menos de 10 caracteres e "longa" caso contrário.
2. Use `enumerate` para listar as mensagens com número, começando em 1.
3. Reescreva o filtro de `validas` como comprehension.
4. Troque `continue` por `break` e explique o que muda no resultado.

## 🏆 Exercício Independente

Escreva um "classificador de lote" que:

- recebe uma lista de textos (alguns vazios, alguns com `?`, alguns com "erro");
- ignora vazios;
- classifica cada um como `pergunta`, `bug` ou `elogio`;
- para no primeiro texto igual a `"FIM"`;
- devolve um dicionário `{categoria: quantidade}`.

Use `for`, `if/elif/else`, `continue`, `break` e um dicionário contador. Depois reescreva **só a parte de contagem** como comprehension de dicionário, se ficar legível.

Critério de sucesso: o lote com 6 textos (incluindo vazio e `"FIM"`) devolve a contagem certa, e o `"FIM"` não aparece em nenhuma categoria.

## 🔄 Revisão Rápida

- **Use** `if` para decidir, `for` para percorrer, `while` quando não sabe quantas vezes.
- **Lembre** que `""`, `[]` e `None` são falsos dentro de um `if`.
- **Prefira** `enumerate` e `zip` a contadores manuais.
- **Garanta** que todo `while` tem uma saída.
- **Escreva** comprehension só quando cabe em uma linha legível.

### 🃏 Flashcards

- **P: Quando usar `while` em vez de `for`?** R: Quando a quantidade de repetições não é conhecida antes.
- **P: O que `continue` faz?** R: Pula para o próximo item, sem sair do loop.
- **P: `[]` dentro de um `if` é verdadeiro ou falso?** R: Falso.
- **P: Como percorrer duas listas ao mesmo tempo?** R: Com `zip`.

## ➡️ Próximo Passo

Você já decide e repete. Na próxima aula: agrupar esse trabalho em funções — com parâmetros, valor padrão e retorno — para não repetir o mesmo bloco em dez lugares.
