## 🎯 Objetivo da Aula

Ao final desta aula você vai ler uma exceção sem pânico, tratar o erro certo (e não "qualquer erro"), criar erro próprio quando o dado é inválido e usar `logging` em vez de `print` para que a falha apareça com contexto. Vai também saber quando **deixar o erro acontecer** — que é mais frequente do que parece.

Isso importa porque sistema de IA falha o tempo todo: API fora do ar, JSON inválido, resposta vazia. Código que engole o erro parece funcionar e mente.

## 💡 Conceito Intuitivo

Pense num **extintor por tipo de incêndio**.

Existe extintor para fogo elétrico, para líquido inflamável, para papel. Se você usa o errado, o fogo aumenta. `except Exception` é o extintor genérico jogado em tudo: apaga a chama da tela e deixa o incêndio escondido atrás da parede.

Erro bem tratado tem três partes: **o que aconteceu**, **o que fazer** e **o registro** para você descobrir depois.

## 📚 Explicação Técnica

### O que é uma exceção

Quando algo impossível acontece, o Python **levanta** (`raise`) uma exceção e interrompe o fluxo. Se ninguém trata, o programa para e mostra o traceback — aquele que você aprendeu a ler de baixo para cima na trilha de inglês técnico.

Os tipos mais comuns:

| Exceção | Quando acontece |
|---|---|
| `KeyError` | chave que não existe no dicionário |
| `IndexError` | posição que não existe na lista |
| `ValueError` | valor com o tipo certo, mas conteúdo inválido |
| `TypeError` | operação com tipo errado (`"1" + 1`) |
| `FileNotFoundError` | arquivo que não está lá |
| `TimeoutError` | a espera estourou |

### `try` / `except` / `else` / `finally`

```python
try:
    numero = int(entrada)
except ValueError:
    print("não é número")
else:
    print(f"dobro: {numero * 2}")   # só roda se não houve erro
finally:
    print("fim")                    # roda sempre, com ou sem erro
```

Regra número um: **capture a exceção específica**. `except ValueError` deixa o `KeyError` aparecer; `except Exception` esconde tudo, inclusive bug seu.

### Tratando e relançando

```python
def carregar_config(caminho):
    try:
        return json.loads(Path(caminho).read_text())
    except FileNotFoundError as erro:
        # Erro esperado: transformo em algo que o resto do sistema entende.
        raise ValueError(f"config ausente: {caminho}") from erro
```

`raise ... from erro` preserva a causa original no traceback. Sem o `from`, você perde a pista.

### Exceção própria

Quando o problema é do **seu domínio**, crie um tipo:

```python
class RespostaInvalida(ValueError):
    """A resposta do modelo não veio no formato esperado."""

def validar_resposta(dados):
    if "texto" not in dados:
        raise RespostaInvalida("resposta sem o campo 'texto'")
    return dados["texto"]
```

Quem chama pode tratar só `RespostaInvalida` e deixar os outros erros subirem.

### `logging` em vez de `print`

```python
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

log.debug("detalhe que só interessa ao desenvolver")
log.info("chamada feita")
log.warning("resposta vazia, tentando de novo")
log.error("falhou de vez: %s", erro)
```

Diferença prática: `print` não tem nível, hora nem destino. `logging` tem os três, e você filtra por nível sem apagar linha. Em produção, `print` some; log fica.

### Quando **não** tratar

- Erro de programação (índice errado, tipo errado): deixe estourar, é bug.
- Erro no meio de um cálculo que não pode produzir resultado parcial: deixe estourar.
- Erro que você não sabe o que fazer com: deixe subir e trate em um lugar só.

Tratar erro é decidir **o que fazer**; se a resposta é "nada", não trate.

### Retry: o erro esperado que merece nova chance

```python
import time

def com_retry(funcao, tentativas=3, espera=1.0):
    for n in range(1, tentativas + 1):
        try:
            return funcao()
        except TimeoutError:
            log.warning("timeout na tentativa %s", n)
            if n == tentativas:
                raise
            time.sleep(espera * n)   # espera crescente
```

Só faça retry do que é **transitório** (timeout, 429). `ValueError` de dado inválido não melhora tentando de novo.

### 🧾 Glossário do módulo

- **Exceção:** erro que interrompe o fluxo normal.
- **Traceback:** rastro de chamadas até o erro.
- **`raise`:** lançar uma exceção.
- **`try` / `except`:** tentar algo e tratar o erro.
- **`else` / `finally`:** o que roda sem erro / o que roda sempre.
- **Log:** registro com nível, hora e mensagem.
- **Retry:** tentar de novo quando o erro é temporário.
- **Fail fast:** falhar cedo e alto, em vez de esconder.

## 💻 Código Comentado

Um pipeline que valida a resposta de um modelo e registra o que aconteceu:

```python
import json
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger(__name__)

class RespostaInvalida(ValueError):
    """O modelo devolveu algo fora do contrato."""

def ler_resposta(bruta: str) -> dict:
    try:
        dados = json.loads(bruta)
    except json.JSONDecodeError as erro:
        # Erro esperado: o modelo às vezes coloca texto em volta do JSON.
        raise RespostaInvalida("não é JSON válido") from erro

    if not isinstance(dados, dict):
        raise RespostaInvalida("JSON deveria ser um objeto")
    if "texto" not in dados:
        raise RespostaInvalida("faltou o campo 'texto'")
    return dados

def processar(bruta: str) -> str:
    try:
        dados = ler_resposta(bruta)
    except RespostaInvalida as erro:
        log.warning("resposta descartada: %s", erro)
        return ""
    log.info("resposta ok, %s caracteres", len(dados["texto"]))
    return dados["texto"]

print(repr(processar('{"texto": "olá"}')))
print(repr(processar('Aqui está: {"texto": "olá"}')))
print(repr(processar('{"resposta": "olá"}')))
```

## 📤 Output Esperado

```text
INFO resposta ok, 3 caracteres
'olá'
WARNING resposta descartada: não é JSON válido
''
WARNING resposta descartada: faltou o campo 'texto'
''
```

Repare que o código **não quebra** e **não mente**: cada resposta ruim vira um aviso com motivo. É isso que você vai procurar no log quando algo falhar em produção.

## 🧪 Exercício Guiado

1. Rode `int("abc")` no terminal e identifique o tipo da exceção.
2. Escreva uma função `dividir(a, b)` que devolve `None` quando `b == 0` — e outra que levanta `ValueError`. Explique quando usar cada uma.
3. Pegue o `com_retry` acima e adapte para tentar de novo só em `TimeoutError`, não em `ValueError`.
4. Troque os `print` de um exercício anterior por `log.info` e compare a saída.

## 🏆 Exercício Independente

Escreva `carregar_json(caminho)` que:

- lê o arquivo com `Path(...).read_text(encoding="utf-8")`;
- devolve o dicionário quando o JSON é válido;
- levanta `ValueError` com mensagem clara quando o arquivo não existe;
- levanta `ValueError` quando o conteúdo não é um objeto JSON;
- registra um `log.warning` em cada falha esperada.

Depois escreva um `main` que chama com três caminhos: um válido que você cria, um inexistente e um com `[1, 2, 3]` dentro.

Critério de sucesso: as três chamadas terminam com mensagens diferentes e nenhuma derruba o programa — e você consegue apontar, no log, qual foi o motivo de cada falha.

## 🔄 Revisão Rápida

- **Capture** a exceção específica, não `Exception`.
- **Use** `raise ... from` para preservar a causa.
- **Registre** com `logging`, não com `print`.
- **Faça retry** só do erro transitório.
- **Deixe estourar** o que é bug de programação.

### 🃏 Flashcards

- **P: Por que `except Exception` é ruim?** R: Esconde também bugs seus e impede você de saber o que falhou.
- **P: O que `finally` garante?** R: Que o bloco roda com ou sem erro.
- **P: Quando criar exceção própria?** R: Quando o erro é do seu domínio e quem chama precisa distingui-lo.
- **P: Que erro merece retry?** R: O transitório (timeout, limite de uso); não o dado inválido.

## ➡️ Próximo Passo

Você já trata o erro dentro do programa. Na próxima aula: o mundo fora dele — ler e escrever arquivos, converter JSON e chamar uma API com timeout — que é onde a maioria dos erros nasce.
