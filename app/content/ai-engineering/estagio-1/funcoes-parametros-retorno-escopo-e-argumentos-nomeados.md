## 🎯 Objetivo da Aula

Ao final desta aula você vai escrever funções que fazem **uma coisa só**, com parâmetros claros, valor padrão quando faz sentido e retorno previsível. Vai entender `*args`/`**kwargs`, o perigo do valor padrão mutável e por que funções pequenas são o que torna um sistema de IA testável.

Isso importa porque toda peça de um sistema de IA é uma função: montar prompt, chamar modelo, validar resposta, salvar resultado. Função confusa = sistema impossível de testar.

## 💡 Conceito Intuitivo

Pense num **formulário de pedido de lanche**.

Tem campos obrigatórios (o lanche), opcionais com padrão (sem cebola, se você não disser nada) e observações livres no fim (`**kwargs`). Se o formulário mistura tudo num campo só, o atendente tem que adivinhar. Uma função é esse formulário: ela diz o que precisa, o que é opcional e o que devolve.

## 📚 Explicação Técnica

### A forma básica

```python
def saudacao(nome: str) -> str:
    """Devolve uma saudação para o nome."""
    return f"Olá, {nome}"

saudacao("Ana")   # 'Olá, Ana'
```

- `def` define; `return` devolve. Sem `return`, a função devolve `None`.
- A docstring (texto entre `"""`) é a explicação que o editor mostra.
- Os tipos (`: str`, `-> str`) não obrigam nada em tempo de execução, mas documentam o contrato.

### Parâmetros com valor padrão

```python
def resumir(texto: str, max_palavras: int = 12) -> str:
    return " ".join(texto.split()[:max_palavras])

resumir("uma frase longa aqui")          # usa 12
resumir("uma frase longa aqui", 3)       # sobrescreve
resumir("uma frase longa aqui", max_palavras=3)  # nomeado, mais claro
```

Argumento **nomeado** (`max_palavras=3`) deixa a chamada legível quando a função tem vários parâmetros. Use sempre que o significado não for óbvio.

### O erro clássico: padrão mutável

```python
def adicionar(item, lista=[]):      # NUNCA faça isso
    lista.append(item)
    return lista

adicionar(1)   # [1]
adicionar(2)   # [1, 2]  <- a mesma lista de antes!
```

O valor padrão é criado **uma vez**, quando a função é definida. Para listas, use `None` e crie dentro:

```python
def adicionar(item, lista=None):
    if lista is None:
        lista = []
    lista.append(item)
    return lista
```

### `*args` e `**kwargs`: quantidade variável

```python
def somar(*numeros):            # recebe quantos vierem, como tupla
    return sum(numeros)

def montar_prompt(**partes):    # recebe pares nome=valor, como dicionário
    return "\n".join(f"{k}: {v}" for k, v in partes.items())

somar(1, 2, 3)                  # 6
montar_prompt(papel="professor", tarefa="explicar")
```

Use com moderação: se a função tem dez parâmetros, o problema é o desenho dela, não a sintaxe.

### Retorno múltiplo (na prática, uma tupla)

```python
def dividir(a: float, b: float) -> tuple[int, float]:
    return int(a // b), a % b

quociente, resto = dividir(7, 2)
```

### Escopo: onde a variável existe

```python
contador = 0

def incrementar():
    global contador   # evite: mexer em variável global é efeito colateral
    contador += 1
```

Prefira **devolver** o valor em vez de alterar o mundo:

```python
def incrementado(valor: int) -> int:
    return valor + 1
```

Função que só usa o que recebe e só devolve resultado é **pura** — e pura é fácil de testar.

### Funções como valor

```python
mensagens.sort(key=lambda m: m["id"], reverse=True)
```

`lambda` é uma função de uma linha, útil como argumento de `sorted`, `map` e `filter`. Se passar de uma expressão, escreva `def`.

### Regras de bolso

| Faça | Evite |
|---|---|
| uma responsabilidade por função | função que valida, chama API e salva |
| nome que diz o que devolve | `processar()`, `fazer()` |
| `return` cedo para casos inválidos | aninhar `if` cinco níveis |
| tipos e docstring | comentário explicando o óbvio |
| parâmetros explícitos | ler variável global escondida |

### 🧾 Glossário do módulo

- **Parâmetro:** o que a função recebe.
- **Argumento:** o valor que você passa na chamada.
- **Valor padrão:** usado quando o argumento não é informado.
- **Argumento nomeado:** passado como `nome=valor`.
- **`*args` / `**kwargs`:** quantidade variável de posicionais / nomeados.
- **Escopo:** região onde a variável existe.
- **Função pura:** só depende dos parâmetros e não altera nada fora.
- **Efeito colateral:** alteração fora da função (arquivo, global, tela).

## 💻 Código Comentado

Um pipeline pequeno, cada função com uma responsabilidade:

```python
def normalizar(texto: str) -> str:
    """Tira espaços das pontas e deixa minúsculo."""
    return texto.strip().lower()

def classificar(texto: str) -> str:
    """Decide a categoria olhando só o texto já normalizado."""
    if "?" in texto or texto.startswith(("como", "quando", "onde")):
        return "pergunta"
    if any(p in texto for p in ("erro", "falha", "não funciona", "quebrou")):
        return "bug"
    return "elogio"

def resumir(texto: str, limite: int = 40) -> str:
    """Corta o texto para caber no log, sem quebrar palavras."""
    if len(texto) <= limite:
        return texto
    return texto[:limite].rsplit(" ", 1)[0] + "..."

def analisar(textos: list[str]) -> dict:
    """Junta as peças: normaliza, classifica e resume. Não imprime nada."""
    resultado = {"pergunta": 0, "bug": 0, "elogio": 0}
    for bruto in textos:
        texto = normalizar(bruto)
        if not texto:
            continue
        categoria = classificar(texto)
        resultado[categoria] += 1
        print(f"[{categoria}] {resumir(texto)}")
    return resultado

print(analisar([
    "  Como troco o e-mail?  ",
    "O app quebrou de novo",
    "Adorei o atendimento!",
    "   ",
]))
```

## 📤 Output Esperado

```text
[pergunta] como troco o e-mail?
[bug] o app quebrou de novo
[elogio] adorei o atendimento!
{'pergunta': 1, 'bug': 1, 'elogio': 1}
```

Cada função pode ser testada sozinha: `classificar("como...")` devolve `"pergunta"` sem tocar em arquivo, API ou tela. É essa separação que a aula de testes vai aproveitar.

## 🧪 Exercício Guiado

1. Escreva `contar_palavras(texto: str) -> int` e teste com `""`, `"uma"` e `"duas palavras"`.
2. Adicione um parâmetro `ignorar_vazias: bool = True` que, quando `False`, conta também espaços como palavras.
3. Explique por que `def lista(itens=[])` é perigoso e reescreva essa função do jeito certo.
4. Transforme `lambda m: m["id"]` em uma função `def` com nome e compare a legibilidade.

## 🏆 Exercício Independente

Pegue o classificador do exercício da aula anterior (lista de textos → contagem por categoria) e **quebre em funções**: `normalizar`, `classificar`, `contar` e `main`.

Regras:

- nenhuma função imprime (só `main` imprime);
- `classificar` recebe texto já normalizado;
- `contar` recebe lista e devolve dicionário;
- `main` recebe a lista e devolve o dicionário.

Critério de sucesso: você consegue chamar `classificar("como faço isso?")` no terminal e receber `"pergunta"` sem nenhum efeito colateral — e `contar([""])` devolve tudo zerado.

## 🔄 Revisão Rápida

- **Uma** responsabilidade por função.
- **Nunca** use lista ou dicionário como valor padrão.
- **Devolva** valores em vez de alterar variáveis globais.
- **Use** argumentos nomeados quando a chamada fica ambígua.
- **Nomeie** pelo que a função devolve, não pelo que ela faz por dentro.

### 🃏 Flashcards

- **P: O que acontece sem `return`?** R: A função devolve `None`.
- **P: Por que `lista=[]` como padrão é perigoso?** R: O mesmo objeto é reutilizado entre chamadas.
- **P: Como receber parâmetros nomeados variáveis?** R: `**kwargs`.
- **P: O que é uma função pura?** R: Uma que só depende dos parâmetros e não altera nada fora.

## ➡️ Próximo Passo

Você já sabe dividir o problema em funções. Na próxima aula: o que fazer quando algo dá errado dentro delas — exceções, `try/except` e logging, para o sistema falhar de forma visível em vez de silenciosa.
