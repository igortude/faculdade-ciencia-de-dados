## 🎯 Objetivo da Aula

Ao final desta aula você vai escolher a estrutura certa para cada dado — lista, dicionário, tupla ou set — e saber por que a escolha importa: com a estrutura errada, o código fica lento, confuso ou dá erro silencioso. Vai também saber criar, acessar, percorrer e transformar essas estruturas, que são 80% do Python do dia a dia.

Isso importa porque uma resposta de API é lista de dicionários, um texto é string, os ids únicos são set. Se você trava aqui, trava em tudo.

## 💡 Conceito Intuitivo

Pense numa mudança de casa.

- **Lista** é a fila de caixas na ordem em que saíram do caminhão: importa a ordem e você acessa "a terceira caixa".
- **Dicionário** é a gaveta com etiqueta: você não conta gavetas, você pede "a gaveta 'documentos'". A etiqueta é a chave.
- **Tupla** é o pacote lacrado: as coisas estão juntas e não mudam de lugar (a coordenada de um ponto, o par "nome, idade").
- **Set** é a peneira de únicos: joga tudo e ficam só os diferentes, sem ordem.

Escolher errado é guardar documentos numa pilha sem etiqueta: funciona até você precisar de um.

## 📚 Explicação Técnica

### Lista: ordem e mudança

```python
mensagens = ["não consigo entrar", "como troco o e-mail?"]
mensagens.append("adorei o atendimento")   # adiciona no fim
mensagens[0]                               # "não consigo entrar"
mensagens[-1]                              # o último
mensagens[1:]                              # do segundo em diante (fatia)
len(mensagens)                             # 3
"adorei o atendimento" in mensagens        # True
```

Use lista quando a **ordem** importa e os itens podem repetir.

### Dicionário: chave -> valor

```python
pedido = {"id": 42, "cliente": "Ana", "total": 129.9}
pedido["cliente"]          # "Ana"
pedido.get("cupom")        # None (sem erro se não existir)
pedido.get("cupom", "—")   # "—" (valor padrão)
list(pedido.keys())        # ['id', 'cliente', 'total']
for chave, valor in pedido.items():
    print(chave, valor)
```

Regra de ouro: **use `.get()` quando a chave pode não existir**. `pedido["cupom"]` num dicionário sem `cupom` levanta `KeyError` — o erro que você viu na aula de inglês técnico.

### Tupla: o pacote que não muda

```python
ponto = (10, 20)
x, y = ponto               # desempacotar
```

Tupla serve para dados **fixos e posicionais**. Funções que "devolvem duas coisas" devolvem uma tupla:

```python
def dividir(a, b):
    return a // b, a % b   # (quociente, resto)
```

### Set: únicos, sem ordem

```python
tags = {"python", "ia", "python"}   # {"python", "ia"}
tags.add("rag")
"rag" in tags                        # True
```

Set é a forma mais rápida de remover duplicados e comparar conjuntos:

```python
docs_antigos = {"a.md", "b.md", "c.md"}
docs_novos = {"b.md", "c.md", "d.md"}
docs_novos - docs_antigos   # {'d.md'} — o que entrou
docs_antigos & docs_novos   # {'b.md', 'c.md'} — em comum
```

### Mutabilidade: a pegadinha que morde

Lista e dicionário são **mutáveis**: duas variáveis podem apontar para o mesmo objeto.

```python
a = [1, 2]
b = a          # NÃO é cópia: é outro nome para a mesma lista
b.append(3)
print(a)       # [1, 2, 3] — surpresa
```

Cópia de verdade: `b = a.copy()` (ou `list(a)`). Tuple e string são imutáveis — `texto.upper()` devolve **outro** texto.

### Qual usar? Uma tabela de decisão

| Pergunta | Estrutura |
|---|---|
| A ordem importa e pode repetir? | lista |
| Quero buscar pelo nome da coisa? | dicionário |
| É um registro fixo (x, y) ou retorno múltiplo? | tupla |
| Preciso de itens únicos / comparar grupos? | set |

### Strings são sequências também

```python
texto = "  Não consigo entrar  "
texto.strip()                  # remove espaços das pontas
texto.lower().split()          # ['não', 'consigo', 'entrar']
"erro" in texto.lower()        # True
",".join(["a", "b"])           # 'a,b'
```

Tudo que você faz com lista (fatiar, `in`, `len`) também vale para string.

### 🧾 Glossário do módulo

- **Lista:** sequência ordenada e mutável.
- **Dicionário:** mapa chave → valor, sem ordem garantida (mas preserva a inserção).
- **Tupla:** sequência imutável.
- **Set:** coleção de itens únicos, sem ordem.
- **Índice:** posição do item (começa em 0; `-1` é o último).
- **Fatia (slice):** pedaço de uma sequência (`lista[1:3]`).
- **Mutável:** que pode ser alterado no lugar.
- **Chave:** o "nome" usado para achar um valor no dicionário.

## 💻 Código Comentado

Um recorte real: mensagens de suporte chegam como lista de dicionários e você precisa de um resumo.

```python
mensagens = [
    {"id": 1, "autor": "ana", "texto": "não consigo entrar", "tags": ["login", "bug"]},
    {"id": 2, "autor": "bia", "texto": "como troco o e-mail?", "tags": ["conta"]},
    {"id": 3, "autor": "ana", "texto": "o app fecha sozinho", "tags": ["bug", "crash"]},
]

# 1) Set: quem são os autores únicos (sem repetir "ana").
autores = {m["autor"] for m in mensagens}

# 2) Dicionário como contador: chave = tag, valor = quantas vezes apareceu.
contagem_tags = {}
for m in mensagens:
    for tag in m["tags"]:
        contagem_tags[tag] = contagem_tags.get(tag, 0) + 1

# 3) Lista: só as mensagens que têm a tag "bug".
bugs = [m for m in mensagens if "bug" in m["tags"]]

# 4) Ordenar por id, do maior para o menor (o "key" diz o que comparar).
mais_recentes = sorted(mensagens, key=lambda m: m["id"], reverse=True)

print("autores:", sorted(autores))
print("tags:", contagem_tags)
print("bugs:", [m["id"] for m in bugs])
print("mais recente:", mais_recentes[0]["texto"])
```

## 📤 Output Esperado

```text
autores: ['ana', 'bia']
tags: {'login': 1, 'bug': 2, 'conta': 1, 'crash': 1}
bugs: [1, 3]
mais recente: o app fecha sozinho
```

Repare que a contagem usa `.get(tag, 0)` para não quebrar na primeira vez que a tag aparece — o padrão "busca ou zero, soma um" é o que você vai repetir em toda contagem.

## 🧪 Exercício Guiado

Com a lista `mensagens` acima, escreva o código que responde:

1. Quantas mensagens cada autor escreveu?
2. Quais tags aparecem em **todas** as mensagens? (dica: interseção de sets)
3. Qual é o texto mais longo?

Faça uma pergunta por vez e rode o código entre elas. Dica: para (1), o dicionário contador; para (2), `set.intersection`.

## 🏆 Exercício Independente

Simule a resposta de uma API com uma lista de 5 dicionários representando produtos (`id`, `nome`, `preco`, `categorias`). Depois:

- remova produtos duplicados por `id` (dica: dicionário por id ou set);
- agrupe os produtos por categoria (dicionário de listas);
- devolva os 3 mais caros (dica: `sorted(..., key=..., reverse=True)[:3]`).

Critério de sucesso: as quatro operações rodam sem `KeyError`, e você consegue explicar por que escolheu lista, dicionário ou set em cada passo.

## 🔄 Revisão Rápida

- **Use** lista para ordem, dicionário para busca por nome, set para únicos.
- **Prefira** `.get()` quando a chave pode faltar.
- **Lembre** que `b = a` não copia lista: use `.copy()`.
- **Percorra** dicionários com `.items()` quando precisar de chave e valor.
- **Combine** estruturas: lista de dicionários é o formato de quase toda API.

### 🃏 Flashcards

- **P: Quando usar dicionário em vez de lista?** R: Quando você busca pelo nome da coisa, não pela posição.
- **P: O que `b = a` faz com uma lista?** R: Cria outro nome para o mesmo objeto, não uma cópia.
- **P: Como remover duplicados mantendo a ordem?** R: Percorrer e guardar em lista só o que ainda não apareceu (ou `dict.fromkeys`).
- **P: O que `.get("x", 0)` devolve se a chave não existir?** R: O valor padrão, `0` — e não levanta erro.

## ➡️ Próximo Passo

Você já guarda e acessa dados. Na próxima aula: tomar decisões e repetir trabalho — `if`, `for`, `while` e as comprehensions que substituem dez linhas por uma.
