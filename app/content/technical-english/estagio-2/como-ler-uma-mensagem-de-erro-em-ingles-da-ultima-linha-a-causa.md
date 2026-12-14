## 🎯 Objetivo da Aula

Ao final desta aula você vai ler um erro em inglês **de baixo para cima**: primeiro a última linha (o erro de verdade), depois o caminho que levou até ele. Vai parar de ler a primeira linha do traceback e vai começar a achar a causa em segundos.

## 💡 Conceito Intuitivo

Pense num pronto-socorro.

A ficha do paciente não começa pelo diagnóstico. Ela começa pelo nome, depois o histórico, depois os exames — e **no fim** vem a conclusão do médico. Se você ler só o topo, sai sem saber o que a pessoa tem.

Um traceback é essa ficha: em cima fica o caminho (onde o programa passou), embaixo fica o diagnóstico (`KeyError: 'name'`). A causa está sempre **na última linha** — e o caminho explica **de onde ela veio**.

## 📚 Explicação Técnica

### A anatomia de um erro em Python

```text
Traceback (most recent call last):
  File "app.py", line 12, in <module>
    resposta = cliente.buscar(nome)
  File "cliente.py", line 8, in buscar
    return self.dados[nome]
KeyError: 'nome'
```

Lendo de baixo para cima:

1. **Última linha — o diagnóstico:** `KeyError: 'nome'`.
   → *Erro de chave: 'nome' não existe.*
2. **Penúltima linha — onde quebrou:** `return self.dados[nome]` em `cliente.py`, linha 8.
3. **Acima — quem chamou:** `app.py`, linha 12, chamou `cliente.buscar(nome)`.
4. **Primeira linha — só o aviso:** `most recent call last` significa "o mais recente é o último".

Alguns avisos que aparecem no meio do caminho, traduzidos:

- `During handling of the above exception, another exception occurred`
  → *Ao tratar o erro acima, outro erro aconteceu.*
- `The above exception was the direct cause of the following exception`
  → *O erro acima foi a causa direta do erro abaixo.*
- `NameError: name 'dados' is not defined`
  → *Erro de nome: 'dados' não foi definido.*

### As palavras que aparecem em todo erro

| Inglês | Tradução | O que indica |
|---|---|---|
| `Traceback` | rastro | o caminho das chamadas |
| `File "...", line N` | arquivo, linha N | onde o programa estava |
| `raised` / `raises` | lançou / lança | quem gerou o erro |
| `during handling of the above exception` | ao tratar o erro acima | um erro aconteceu *dentro* do tratamento de outro |
| `caused by` | causado por | a causa real (em APIs HTTP) |
| `unexpected` | inesperado | o valor não era o que a função aceita |
| `missing` / `required` | faltando / obrigatório | falta um campo ou parâmetro |

### O detalhe que engana: erro dentro de erro

Quando aparece `During handling of the above exception, another exception occurred`, existem **dois** erros. O de baixo é o que estourou por último; o de cima é o original. Leia o de baixo primeiro e depois suba para entender o que o código tentou fazer para "consertar".

### 🧾 Glossário do módulo

- **Traceback:** rastro de chamadas até o erro.
- **Exception:** exceção, o erro em si.
- **Raise:** lançar um erro.
- **Line:** linha do arquivo.
- **Caused by:** causado por (a origem).
- **Unexpected:** inesperado.
- **Missing:** faltando.

## 💻 Código Comentado

O mesmo erro, agora com a leitura anotada em cada linha:

```python
# ERRO REAL, COMO APARECE NO TERMINAL
# Traceback (most recent call last):              <- aviso: leia o fim primeiro
#   File "app.py", line 12, in <module>           <- quem chamou
#     resposta = cliente.buscar(nome)             <- a chamada
#   File "cliente.py", line 8, in buscar          <- onde quebrou
#     return self.dados[nome]                     <- a linha exata
# KeyError: 'nome'                                <- DIAGNÓSTICO: chave não existe
```

```python
# A LEITURA, EM PORTUGUÊS
# 1. O programa tentou buscar a chave 'nome'.
# 2. O dicionário self.dados não tem essa chave.
# 3. A chamada veio de app.py, linha 12.
# Ação: conferir se a chave existe antes de buscar, ou usar .get("nome").
```

## 📤 Output Esperado

Um erro bem lido vira uma frase sua, em português:

```text
"O dicionário não tem a chave 'nome'; a chamada veio de app.py linha 12.
Provável causa: o nome chegou vazio ou com outro texto."
```

Se você não consegue escrever essa frase, ainda não leu o erro: leu o susto.

## 🧪 Exercício Guiado

Para cada erro, diga **em português**: (a) o diagnóstico da última linha, (b) onde quebrou, (c) uma causa provável.

1. ```text
   KeyError: 'email'
   ```
   (contexto: `usuario = dados["email"]`)

2. ```text
   ValueError: invalid literal for int() with base 10: 'abc'
   ```

3. ```text
   TimeoutError: The request timed out after 30 seconds.
   ```

Dica: em (2), `invalid literal` significa "texto inválido"; em (3), o número já diz onde olhar.

## 🏆 Exercício Independente

Reproduza um erro de propósito — por exemplo, abra o Python e rode:

```python
dados = {"nome": "Ana"}
print(dados["email"])
```

Copie o traceback inteiro e anote, **em inglês**, três linhas:

- `Error type:`
- `Where it failed:` (arquivo e linha)
- `Likely cause:` (uma frase sua)

Critério de sucesso: a linha `Likely cause` está em inglês e explica o erro **sem repetir a mensagem do Python**.

## 🔄 Revisão Rápida

- **Leia** a última linha primeiro: é o diagnóstico.
- **Suba** o traceback para achar onde e quem chamou.
- **Separe** dois erros quando aparecer "another exception occurred".
- **Escreva** a causa com suas palavras antes de mexer no código.
- **Evite** ler a primeira linha e sair correndo para o Stack Overflow.

### 🃏 Flashcards

- **P: Onde está o diagnóstico de um traceback?** R: Na última linha.
- **P: O que `Traceback (most recent call last)` avisa?** R: Que a chamada mais recente é a última da lista.
- **P: O que significa "another exception occurred"?** R: Um segundo erro aconteceu enquanto o código tratava o primeiro.
- **P: O que fazer antes de corrigir?** R: Escrever em uma frase qual é a causa provável.

## ➡️ Próximo Passo

Você já sabe achar o diagnóstico. Na próxima aula: os três erros que vão aparecer toda semana — `KeyError`, `ValueError` e `Timeout` — e o que cada um está pedindo de você.
