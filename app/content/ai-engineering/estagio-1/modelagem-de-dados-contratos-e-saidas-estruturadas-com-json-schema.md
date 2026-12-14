## 🎯 Objetivo da Aula

Ao final desta aula você vai saber escrever um contrato de dados de verdade — JSON Schema e Pydantic — e usar esse contrato para obrigar a IA a responder num formato que o sistema consegue ler. É a evolução prática da aula de JSON da Fundação: aqui você define o formato antes de escrever o código, e o contrato vira teste.

## 💡 Conceito Intuitivo

Pense num formulário de cartório.

Não é um papel em branco onde cada um escreve como quer. É uma ficha com campos numerados, alguns obrigatórios, outros opcionais, e uma regra para cada um ("data no formato DD/MM/AAAA"). O cartório aceita ou devolve.

Contrato de dados é esse formulário, mas legível por computador. A IA preenche; o contrato decide se a ficha está válida. Se o modelo inventar um campo, o contrato recusa. Se faltar um obrigatório, recusa também.

## 📚 Explicação Técnica

### Desmontando os termos

**JSON Schema** é um documento que descreve um JSON: quais campos existem, de que tipo, quais são obrigatórios, quais valores são permitidos. É a linguagem comum entre linguagens de programação diferentes.

**Pydantic** é a implementação em Python: você escreve uma classe, e ela valida, converte e documenta. O FastAPI usa Pydantic por baixo.

**Contract-first** é a prática de definir o contrato **antes** do código. Vantagem: você descobre cedo que dois sistemas esperavam coisas diferentes, em vez de descobrir em produção.

**Enums** restringem valores a uma lista. `status: "aberto" | "fechado"` impede o modelo de inventar `"em andamento"`.

**Campos opcionais com default** evitam quebra: `None` significa "não informado", e não "invente algo".

### As três camadas de proteção

1. **Schema no provedor** (structured output): o modelo é forçado a obedecer.
2. **Validação no código** (Pydantic): confere de novo, porque o provedor pode falhar.
3. **Regra de negócio**: mesmo válido, o dado pode ser absurdo (`idade: 999`). Isso é validação semântica.

### 🧾 Glossário do módulo

- **JSON Schema:** descrição formal de um JSON.
- **Pydantic:** biblioteca Python de validação por tipo.
- **Contract-first:** definir o contrato antes do código.
- **Enum:** lista fechada de valores permitidos.
- **Campo obrigatório:** precisa existir para o dado ser aceito.
- **Validação semântica:** conferir se o valor faz sentido, não só o tipo.

## 💻 Código Comentado

```python
from enum import Enum
from pydantic import BaseModel, Field, ValidationError


class Categoria(str, Enum):
    # Lista fechada: o modelo não pode inventar "outro" nem "talvez"
    duvida = "duvida"
    reclamacao = "reclamacao"
    elogio = "elogio"


class Classificacao(BaseModel):
    categoria: Categoria
    confianca: float = Field(..., ge=0, le=1)      # entre 0 e 1
    resumo: str = Field(..., min_length=5, max_length=200)
    precisa_humano: bool = False                  # default seguro


# Simula o que o modelo devolveu
respostas = [
    {"categoria": "reclamacao", "confianca": 0.92, "resumo": "Produto chegou quebrado"},
    {"categoria": "talvez", "confianca": 0.5, "resumo": "Não sei classificar"},
    {"categoria": "duvida", "confianca": 1.7, "resumo": "Como faço?"},
]

for bruta in respostas:
    try:
        c = Classificacao(**bruta)               # valida e converte
        print(f"OK   {c.categoria.value} ({c.confianca}) -> humano? {c.precisa_humano}")
    except ValidationError as e:
        # O contrato recusou: aqui você manda para revisão humana
        campos = ", ".join(erro["loc"][0] for erro in e.errors())
        print(f"FALHA campos inválidos: {campos}")
```

## 📤 Output Esperado

```
OK   reclamacao (0.92) -> humano? False
FALHA campos inválidos: categoria
FALHA campos inválidos: confianca
```

As duas respostas ruins foram barradas **antes** de chegar na regra de negócio. Sem contrato, `talvez` viraria categoria válida e `1.7` viraria confiança de 170% — e o erro apareceria longe, difícil de rastrear.

## 🧪 Exercício Guiado

Escreva um modelo Pydantic para um "pedido de suporte" com:

1. `titulo`: texto, 5 a 80 caracteres.
2. `prioridade`: lista fechada (`baixa`, `media`, `alta`).
3. `descricao`: texto, mínimo 20 caracteres.
4. `pode_esperar`: booleano, default `True`.

Depois teste mentalmente: o que acontece se `prioridade` vier `"urgente"`?

Dica: `Enum` fecha a lista; `Field(ge=..., le=...)` limita números.

## 🏆 Exercício Independente

Defina o contrato de saída de um extrator de notas fiscais, com pelo menos:

- `valor_total` (número, maior que zero);
- `itens` (lista, no mínimo 1);
- `data` (texto no formato AAAA-MM-DD);
- `confianca` (0 a 1).

Depois escreva a regra: o que o sistema faz quando `confianca < 0.7`?

Critério de sucesso: existe uma ação definida para baixa confiança (revisão humana) e o contrato impede lista vazia.

## 🔄 Revisão Rápida

- **Lembre que** contrato vem antes do código.
- **Use** `Enum` para impedir valor inventado.
- **Evite** confiar só no schema do provedor: valide no seu código também.
- **Pense** em três camadas: provedor, código, negócio.
- **Sempre** defina o destino do dado inválido — recusar não basta.

### 🃏 Flashcards

- **P: O que é contract-first?** R: Definir o formato dos dados antes de implementar o código.
- **P: Para que serve um `Enum` no contrato?** R: Restringir o valor a uma lista fechada, impedindo invenção.
- **P: O que é validação semântica?** R: Conferir se o valor faz sentido no mundo, além do tipo estar correto.

## ➡️ Próximo Passo

Com contrato definido, você já pode guardar dados com segurança. A próxima aula fecha o Bloco 1: SQL e banco vetorial trabalhando juntos — o armazenamento híbrido que sustenta RAG.

Quer o mergulho? `01-fundamentals/05-data-modeling`.
