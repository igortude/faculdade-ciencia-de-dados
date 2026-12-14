## 🎯 Objetivo da Aula

Ao final desta aula você vai criar classes só quando elas resolvem algo, usar `dataclass` para transformar dicionário solto em contrato com nome, validar no momento da criação e separar o código em módulos que se importam sem bagunça. Vai também saber por que **não** criar uma classe para tudo.

Isso importa porque, em sistema de IA, os dados viajam em formatos fixos: mensagem, documento, resposta, avaliação. Um dicionário sem contrato deixa erro passar; uma dataclass com validação para na hora.

## 💡 Conceito Intuitivo

Pense numa **ficha de cadastro**.

Um dicionário é um papel onde cada funcionário anota o que quer, com o nome que quer — um dia é `email`, no outro é `e_mail`, e ninguém percebe. A ficha de cadastro tem campos impressos, com nome fixo e regra: "idade não pode ser negativa".

Classe é a ficha impressa. `dataclass` é a ficha pronta que o Python já imprime para você, com menos papelada.

## 📚 Explicação Técnica

### Classe: o mínimo que você precisa

```python
class Mensagem:
    def __init__(self, autor: str, texto: str):
        self.autor = autor          # atributo
        self.texto = texto

    def resumo(self, limite: int = 40) -> str:
        return self.texto[:limite] + ("..." if len(self.texto) > limite else "")

m = Mensagem("ana", "não consigo entrar no sistema")
print(m.resumo(10))   # 'não consigo...'
```

- `__init__` é chamado na criação e guarda o estado.
- `self` é "este objeto"; sem ele, a função não sabe de qual mensagem está falando.
- Método é função que usa `self`.

### `dataclass`: a mesma coisa com menos código

```python
from dataclasses import dataclass

@dataclass
class Mensagem:
    autor: str
    texto: str
    tags: tuple[str, ...] = ()

m = Mensagem("ana", "não consigo entrar")
print(m)          # Mensagem(autor='ana', texto='não consigo entrar', tags=())
```

O decorador `@dataclass` escreve `__init__`, `__repr__` e `__eq__` por você. Ganha-se legibilidade: os campos aparecem no topo, como uma ficha.

### Validação no momento da criação

```python
@dataclass
class Mensagem:
    autor: str
    texto: str

    def __post_init__(self):
        if not self.autor.strip():
            raise ValueError("autor é obrigatório")
        if not self.texto.strip():
            raise ValueError("texto é obrigatório")
```

`__post_init__` roda logo depois do `__init__` gerado. É o lugar da regra: objeto inválido não nasce.

### Imutável quando o dado é imutável

```python
@dataclass(frozen=True)
class Ponto:
    x: int
    y: int

# Ponto(1, 2).x = 3  -> FrozenInstanceError
```

Use `frozen=True` para dado que não deve mudar (coordenada, id, configuração). O Python passa a impedir `=`.

### `default_factory` para coleções

```python
from dataclasses import dataclass, field

@dataclass
class Lote:
    itens: list[str] = field(default_factory=list)
```

`default_factory=list` cria uma lista **nova** por objeto — é a correção do `lista=[]` que você viu na aula de funções.

### Dataclass ou dicionário?

| Situação | Use |
|---|---|
| dado que atravessa o sistema, com campos fixos | dataclass |
| JSON que chega de fora, antes de validar | dicionário |
| configuração com dezenas de campos opcionais | dataclass |
| contador/agrupamento temporário | dicionário |

Regra prática: **valide o dicionário na fronteira e converta para dataclass** dali para dentro.

### Módulos e pacotes

Um **módulo** é um arquivo `.py`; um **pacote** é uma pasta com `__init__.py`.

```text
projeto/
  main.py            # ponto de entrada
  modelos.py         # dataclasses
  servicos.py        # regras
  tests/
    test_servicos.py
```

```python
# main.py
from modelos import Mensagem
from servicos import classificar

if __name__ == "__main__":
    m = Mensagem("ana", "não consigo entrar")
    print(classificar(m))
```

`if __name__ == "__main__":` garante que o bloco só roda quando o arquivo é executado, não quando é importado. Sem isso, importar um módulo dispara o código dele.

Imports relativos (`from .modelos import ...`) existem, mas para projeto pequeno o import absoluto é mais fácil de ler e testar.

### Herança: quase nunca

```python
class ErroDeIA(Exception): ...          # herdar de Exception: ok
class Resposta(ErroDeIA): ...           # herdar de dado: cuidado
```

Herança serve para "é um tipo de". Para "tem um", use composição:

```python
@dataclass
class Analise:
    mensagem: Mensagem          # tem uma mensagem
    categoria: str
```

Composição é mais fácil de mudar e de testar. Herança profunda vira o código que ninguém mexe.

### 🧾 Glossário do módulo

- **Classe:** molde que descreve dados e comportamento.
- **Objeto:** instância criada a partir da classe.
- **`__init__`:** método chamado na criação.
- **`self`:** referência ao próprio objeto.
- **Dataclass:** classe com `__init__`/`__repr__` gerados.
- **`frozen`:** dataclass imutável.
- **`__post_init__`:** validação após a criação.
- **Módulo:** arquivo `.py` importável.
- **Pacote:** pasta de módulos com `__init__.py`.
- **Composição:** objeto que contém outro.
- **Herança:** objeto que é um tipo de outro.

## 💻 Código Comentado

Da resposta crua da API até um objeto válido, em um módulo só:

```python
# modelos.py
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Mensagem:
    id: int
    autor: str
    texto: str
    tags: tuple[str, ...] = field(default=())

    def __post_init__(self):
        if self.id <= 0:
            raise ValueError("id deve ser positivo")
        if not self.texto.strip():
            raise ValueError("texto vazio")

    @classmethod
    def de_dict(cls, dados: dict) -> "Mensagem":
        """Converte o dicionário da API, falhando cedo se faltar campo."""
        return cls(
            id=dados["id"],
            autor=dados.get("autor", "desconhecido"),
            texto=dados["texto"],
            tags=tuple(dados.get("tags", ())),
        )
```

```python
# main.py
from modelos import Mensagem

cru = {"id": 1, "texto": "não consigo entrar", "tags": ["login", "bug"]}
m = Mensagem.de_dict(cru)
print(m)
print(m.tags)

try:
    Mensagem.de_dict({"id": 2, "texto": "   "})
except ValueError as erro:
    print("recusada:", erro)
```

## 📤 Output Esperado

```text
Mensagem(id=1, autor='desconhecido', texto='não consigo entrar', tags=('login', 'bug'))
('login', 'bug')
recusada: texto vazio
```

A mensagem inválida não chega a circular: morre na criação, com motivo. Daqui para dentro do sistema, todo mundo pode confiar no tipo.

## 🧪 Exercício Guiado

1. Crie uma `dataclass` `Produto` com `nome`, `preco` e `categorias` (tupla), validando `preco > 0`.
2. Instancie com dado válido e com `preco=0`; veja a exceção.
3. Crie `de_dict` como no exemplo e teste com um dicionário sem `categorias`.
4. Explique a diferença entre `field(default=())` e `field(default_factory=list)`.

## 🏆 Exercício Independente

Organize o exercício de coleções (lista de produtos vinda de uma "API") em três arquivos:

- `modelos.py` — dataclass `Produto` com validação e `de_dict`;
- `servicos.py` — funções `deduplicar`, `agrupar_por_categoria`, `mais_caros`;
- `main.py` — cria os dados, converte, chama os serviços e imprime.

Critério de sucesso: `python main.py` roda, um produto inválido (preço negativo) é recusado com mensagem clara, e `servicos.py` pode ser importado sem executar nada.

## 🔄 Revisão Rápida

- **Use** dataclass para dado que atravessa o sistema.
- **Valide** em `__post_init__`; objeto inválido não nasce.
- **Prefira** `frozen=True` para dado que não muda.
- **Use** `default_factory` para listas e dicionários.
- **Separe** em módulos por responsabilidade, com `if __name__ == "__main__"`.

### 🃏 Flashcards

- **P: O que `@dataclass` gera?** R: `__init__`, `__repr__` e `__eq__` a partir dos campos.
- **P: Onde validar o dado da dataclass?** R: Em `__post_init__`.
- **P: Por que `field(default_factory=list)`?** R: Para cada objeto ter a própria lista.
- **P: Dataclass ou dicionário?** R: Dicionário na fronteira (JSON); dataclass dentro do sistema.

## ➡️ Próximo Passo

Você já dá forma ao dado. Na próxima aula: a versão prática de tipagem, `async` e arquitetura em camadas — o que separa um script que funciona de um serviço que aguenta espera de rede.
