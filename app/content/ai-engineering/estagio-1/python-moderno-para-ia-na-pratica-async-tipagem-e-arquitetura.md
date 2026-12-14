## 🎯 Objetivo da Aula

Ao final desta aula você vai entender três coisas que separam código de estudante de código de produção: `async` (fazer várias coisas sem travar), tipagem de verdade (contrato que o editor verifica) e arquitetura em camadas (onde cada coisa mora). É a versão prática do que você viu na Fundação.

## 💡 Conceito Intuitivo

Imagine uma lanchonete com um único atendente.

No modo **síncrono**, ele anota o pedido, vai até a cozinha, espera o lanche ficar pronto, volta, entrega, e só então atende o próximo. A fila cresce.

No modo **assíncrono**, ele anota o pedido, entrega a comanda na cozinha e já atende o próximo enquanto o lanche é feito. Quando fica pronto, ele chama. Uma pessoa atende muito mais gente.

`async` é isso: enquanto espera a resposta de uma API (que pode levar segundos), o programa faz outra coisa em vez de ficar parado.

## 📚 Explicação Técnica

### Desmontando os termos

**`async` / `await`** é a sintaxe de concorrência do Python. Você marca uma função com `async def` e, quando ela vai esperar algo lento, usa `await`. A palavra `await` significa "aqui eu posso esperar sem travar o resto".

Regra prática: toda operação de rede (chamar LLM, buscar API, consultar banco remoto) deve ser assíncrona. Operação de CPU (conta pesada) não ganha nada com async.

**Tipagem com `TypedDict`, `Protocol` e validação** vai além do `int`/`str`. `TypedDict` descreve dicionários com chaves fixas; `Protocol` descreve "qualquer objeto que tenha este método". Isso permite trocar a implementação real por um dublê nos testes.

**Arquitetura em camadas** separa três responsabilidades:

- **Rota** (router): recebe HTTP, valida entrada, devolve resposta. Não pensa.
- **Serviço** (service): a regra de negócio. Não sabe o que é HTTP.
- **Acesso a dados** (repository): fala com banco e APIs externas. Não sabe regra de negócio.

A vantagem é concreta: dá para testar o serviço sem subir servidor, e trocar o banco sem tocar na regra.

### 🧾 Glossário do módulo

- **Concorrência:** fazer várias tarefas progredirem ao mesmo tempo.
- **`await`:** ponto em que a função espera algo lento sem travar o programa.
- **Event loop:** o "gerente" que decide quem roda enquanto os outros esperam.
- **TypedDict:** dicionário com chaves e tipos declarados.
- **Protocol:** contrato estrutural ("tenha este método"), sem herança.
- **Camada:** divisão de responsabilidade no código.
- **Dublê (mock):** objeto falso usado em teste no lugar do real.

## 💻 Código Comentado

```python
import asyncio
from typing import Protocol, TypedDict


class Resposta(TypedDict):
    texto: str
    modelo: str


class ProvedorDeIA(Protocol):
    """Qualquer coisa que saiba responder texto serve — local ou remoto."""
    async def responder(self, pergunta: str) -> Resposta: ...


class ProvedorFalso:
    """Dublê para testar a regra sem chamar modelo de verdade."""
    async def responder(self, pergunta: str) -> Resposta:
        await asyncio.sleep(0.1)  # simula a latência de rede
        return {"texto": f"eco: {pergunta}", "modelo": "falso"}


async def responder_tres(provedor: ProvedorDeIA) -> list[Resposta]:
    """Dispara três perguntas em paralelo, em vez de uma por vez."""
    perguntas = ["o que é token?", "o que é RAG?", "o que é agente?"]
    return await asyncio.gather(*(provedor.responder(p) for p in perguntas))


async def main() -> None:
    respostas = await responder_tres(ProvedorFalso())
    for r in respostas:
        print(f"[{r['modelo']}] {r['texto']}")


asyncio.run(main())
```

## 📤 Output Esperado

```
[falso] eco: o que é token?
[falso] eco: o que é RAG?
[falso] eco: o que é agente?
```

As três respostas saem praticamente juntas, porque foram disparadas em paralelo com `gather`. Se fossem sequenciais com um `sleep` de 0,1 s cada, o total seria 0,3 s; em paralelo, próximo de 0,1 s. Com chamadas de LLM de 2 s, a diferença é a de um produto que parece rápido e um que parece travado.

## 🧪 Exercício Guiado

Responda em uma frase cada:

1. Por que `async` ajuda ao chamar um LLM, mas não ajuda ao calcular uma raiz quadrada?
2. O que o `Protocol ProvedorDeIA` permite fazer nos testes?
3. Em qual camada mora a regra "se a pergunta for vazia, recusar"? E em qual mora `POST /chat`?

Dica para a 3: HTTP é porta de entrada; regra é negócio.

## 🏆 Exercício Independente

Escreva uma versão síncrona e uma assíncrona de uma função que chama três "APIs" (use `time.sleep` e `asyncio.sleep` para simular 1 s cada). Meça o tempo das duas com `time.perf_counter()` e explique a diferença.

Critério de sucesso: a síncrona leva ~3 s, a assíncrona ~1 s, e sua explicação menciona que a assíncrona sobrepõe as esperas.

## 🔄 Revisão Rápida

- **Lembre que** `await` é esperar sem travar o resto.
- **Use** async para rede, não para conta.
- **Evite** misturar regra de negócio com código HTTP.
- **Prefira** `Protocol` para permitir trocar modelo real por dublê.
- **Pense** em camadas como fronteiras de teste.

### 🃏 Flashcards

- **P: Quando `async` traz ganho real?** R: Em operações de espera, como rede, banco remoto e chamadas de modelo.
- **P: O que é um `Protocol`?** R: Um contrato estrutural que exige métodos, sem herança.
- **P: Qual camada fala HTTP?** R: A rota (router); a regra fica no serviço.

## ➡️ Próximo Passo

Sabendo organizar código assíncrono e em camadas, falta a prova de que ele funciona: testes com `pytest` e o projeto que fecha o estágio — ler entrada, chamar o modelo, validar a resposta e gravar o resultado, com 6 testes verdes.

Quer o mergulho? `01-fundamentals/03-python-for-ai` e `01-fundamentals/04-fastapi`.
