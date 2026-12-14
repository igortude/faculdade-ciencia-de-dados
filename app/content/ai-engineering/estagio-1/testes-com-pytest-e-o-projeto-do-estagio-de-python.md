## 🎯 Objetivo da Aula

Ao final desta aula você vai escrever teste com `pytest` — nome de arquivo, nome de função, `assert`, fixture para não repetir setup — e vai saber o que testar primeiro. E vai fechar o estágio montando o **projeto de Python**: um programa que lê um arquivo, chama uma API de modelo, valida a resposta e grava o resultado, com testes que provam cada parte.

Isso importa porque teste é a única prova de que o código funciona que não depende da sua memória. Sem teste, cada mudança vira aposta.

## 💡 Conceito Intuitivo

Pense numa **checagem de carro antes da viagem**.

Ninguém desmonta o motor no posto: existe uma lista curta — pneu, óleo, água, luz. Cada item é uma verificação pequena, objetiva, que diz "ok" ou "não ok". Você não "acha" que o pneu está bom; você mede.

Teste é essa lista, escrita uma vez, para rodar em dez segundos, toda vez. E ele não testa "o carro": testa o pneu, o óleo, a luz — uma peça por vez.

## 📚 Explicação Técnica

### O mínimo do `pytest`

Sem classe, sem herança, sem `self`:

```python
# tests/test_matematica.py
from app.matematica import media

def test_media_de_dois_numeros():
    assert media([10, 20]) == 15.0

def test_media_de_lista_vazia_levanta_erro():
    import pytest
    with pytest.raises(ValueError):
        media([])
```

Três regras e o `pytest` acha o teste sozinho: arquivo `test_*.py` (ou `*_test.py`), função `test_*`, e falha = exceção (normalmente do `assert`). Rode com `pytest -q` na raiz do projeto.

### `assert` mostra o motivo

O `pytest` reescreve o `assert` para mostrar os dois lados da comparação:

```text
assert media([10, 20]) == 15.0
E   assert 15.03 == 15.0
```

Isso substitui o `print` de depuração na maioria dos casos.

### Casos de borda são o teste que vale

Teste do caminho feliz raramente acha bug. A lista que importa:

| Caso | Exemplo |
|---|---|
| vazio | `media([])`, `""`, `{}` |
| limite | zero, negativo, 1 item |
| tipo errado | texto onde se espera número |
| entrada suja | espaços, `None`, JSON com texto em volta |
| ida e volta | salvar e ler devolve o mesmo dado |

### Fixture: setup sem repetição

```python
import pytest

@pytest.fixture
def mensagens():
    return [
        {"id": 1, "texto": "não consigo entrar", "tags": ["login", "bug"]},
        {"id": 2, "texto": "como troco o e-mail?", "tags": ["conta"]},
    ]

def test_conta_bugs(mensagens):
    assert contar_bugs(mensagens) == 1
```

Fixture é função que prepara dado. O `pytest` injeta pelo nome do parâmetro. Ela roda de novo a cada teste — sem estado compartilhado entre testes.

### Fixture com arquivo temporário

```python
def test_salvar_e_ler(tmp_path):
    caminho = tmp_path / "dados.json"
    salvar_json(caminho, {"a": 1})
    assert ler_json(caminho) == {"a": 1}
```

`tmp_path` é pasta temporária exclusiva do teste, apagada depois. Nunca escreva teste que depende de arquivo que já existe na sua máquina.

### Não chame a API de verdade no teste

Teste que depende de rede é lento, custa dinheiro e falha quando o serviço cai — e aí você não sabe se o problema é seu código ou a internet. Isole a chamada:

```python
def resposta_falsa(prompt: str) -> str:
    return '{"texto": "olá"}'

def test_pipeline_usa_resposta_do_modelo():
    resultado = processar("oi", chamar_modelo=resposta_falsa)
    assert resultado == "olá"
```

O truque é a função **receber** a chamada de modelo como parâmetro (valor padrão = a real). `pytest` também tem `monkeypatch` para trocar função importada, mas passar como parâmetro é mais simples de ler.

### Quantos testes? Onde parar

- Regra de negócio (classificar, validar, calcular): teste todos os ramos.
- Fronteira (arquivo, HTTP, banco): teste o caminho de erro, não cada campo.
- Interface (HTML, CLI): teste manual ou e2e, não unitário.

Cobertura é indicador, não meta. 100% de cobertura com `assert True` não prova nada.

### O projeto do estágio de Python

O entregável que fecha este estágio — e que vira a primeira linha do seu portfólio:

```text
projeto/
  modelo.py        # chama a API (ou devolve resposta fixa, se não houver chave)
  validacao.py     # valida o JSON recebido e levanta erro próprio
  armazenamento.py # salva/lê resultado em JSON no disco
  main.py          # junta as três peças: entrada -> modelo -> validação -> disco
  tests/
    test_validacao.py
    test_armazenamento.py
    test_main.py
  README.md        # 5 linhas: o que faz, como rodar, o que precisa
```

Requisitos:

1. Lê uma entrada (arquivo ou argumento de linha de comando).
2. Chama o modelo com um prompt montado por template (aula de prompt).
3. Valida a resposta com try/except e exceção própria (aula de erros).
4. Grava o resultado em JSON com `encoding="utf-8"` (aula de arquivos).
5. Usa dataclass para o resultado (aula de classes).
6. Tem **pelo menos 6 testes**: caminho feliz, resposta inválida, arquivo inexistente, JSON malformado, ida e volta do armazenamento, e um caso de borda que você escolher.
7. `pytest -q` verde e `python main.py` roda do zero.

Critério de pronto, o mesmo dos outros estágios: **comando de execução + README de 5 linhas + uma saída de exemplo**. Isso é o que você mostra quando perguntarem "você já fez algo?".

### 🧾 Glossário do módulo

- **Teste unitário:** testa uma função isolada.
- **`assert`:** afirmação que falha se for falsa.
- **Fixture:** função que prepara dado para o teste.
- **`tmp_path`:** pasta temporária por teste.
- **Mock / dublê:** substituto de uma dependência real (API, banco).
- **Cobertura:** quanto do código foi executado pelos testes.
- **Caso de borda:** entrada no limite (vazio, zero, negativo).
- **Regressão:** o que funcionava e passou a falhar depois de uma mudança.
- **Teste flaky:** o que às vezes passa e às vezes falha sem mudança no código.

## 💻 Código Comentado

O coração do projeto: validação testável, sem rede.

```python
# validacao.py
import json

class RespostaInvalida(ValueError):
    """A resposta do modelo não respeita o contrato."""

def validar(bruta: str) -> dict:
    """Recebe o texto cru do modelo e devolve o dicionário validado."""
    try:
        dados = json.loads(bruta)
    except json.JSONDecodeError as erro:
        raise RespostaInvalida("não é JSON válido") from erro
    if not isinstance(dados, dict):
        raise RespostaInvalida("JSON deveria ser um objeto")
    texto = dados.get("texto")
    if not isinstance(texto, str) or not texto.strip():
        raise RespostaInvalida("campo 'texto' ausente ou vazio")
    return {"texto": texto.strip()}
```

```python
# tests/test_validacao.py
import pytest
from validacao import RespostaInvalida, validar

def test_json_valido():
    assert validar('{"texto": "olá"}') == {"texto": "olá"}

def test_texto_em_volta_do_json():
    # O modelo às vezes escreve "Aqui está: {...}" — isso tem que falhar.
    with pytest.raises(RespostaInvalida):
        validar('Aqui está: {"texto": "olá"}')

def test_texto_vazio():
    with pytest.raises(RespostaInvalida):
        validar('{"texto": "   "}')
```

```text
$ pytest -q
...                                                    [100%]
3 passed in 0.02s
```

## 📤 Output Esperado

```text
$ pytest -q
......                                                 [100%]
6 passed in 0.11s
```

Seis testes, décimos de segundo, nenhuma chamada de rede. É essa a velocidade que faz você rodar antes de cada commit — e é isso que separa "acho que funciona" de "provei que funciona".

## 🧪 Exercício Guiado

Com o `validar` acima:

1. Rode os três testes e confirme que passam.
2. Escreva o teste para `validar('{"texto": 123}')` — o campo existe, mas não é string. Qual exceção você espera?
3. Escreva o teste para `validar('[1, 2, 3]')`.
4. Quebre o `validar` de propósito (apague a checagem de `strip()`) e veja **qual teste** falha. Esse é o valor do teste: ele aponta o item exato.

## 🏆 Exercício Independente

Monte o projeto do estágio conforme a estrutura acima.

Ordem sugerida (e é a ordem que funciona):

1. `validacao.py` + testes. É a peça mais fácil de testar e a que mais protege.
2. `armazenamento.py` + teste de ida e volta usando `tmp_path`.
3. `modelo.py` com uma resposta fixa (sem chave de API) para poder testar sem rede.
4. `main.py` juntando as peças, e um teste de fumaça: roda com entrada válida e confere o arquivo gerado.
5. Só no fim troque a resposta fixa pela chamada real, mantendo a assinatura.

Critério de sucesso: `pytest -q` verde com 6+ testes, `python main.py` roda do zero em outra pasta, e o README tem as 5 linhas. Se falhar um teste depois de uma mudança, você sabe qual peça quebrou sem abrir o depurador.

## 🔄 Revisão Rápida

- **Nomeie** `test_*.py` e `test_*` — o `pytest` acha sozinho.
- **Teste** borda antes do caminho feliz.
- **Isole** rede e disco: parâmetro, fixture ou `tmp_path`.
- **Nunca** deixe teste depender de arquivo ou serviço da sua máquina.
- **Encerre** o estágio com o projeto rodando + README + 6 testes.

### 🃏 Flashcards

- **P: Como o `pytest` encontra os testes?** R: Por nome: arquivo `test_*.py` e função `test_*`.
- **P: O que é uma fixture?** R: Função que prepara o dado do teste e é injetada pelo nome do parâmetro.
- **P: Como testar código que chama API?** R: Passando a chamada como parâmetro (ou mock) e testando com resposta fixa.
- **P: Cobertura de 100% garante que funciona?** R: Não; garante que a linha rodou, não que o resultado está certo.

## ➡️ Próximo Passo

Você fechou Python: ambiente, coleções, fluxo, funções, erros, arquivos/HTTP, classes e testes — com um projeto rodando. No próximo estágio você usa essa base para os Fundamentos da Engenharia de IA: a profissão, LLMs por dentro e FastAPI.
