## 🎯 Objetivo da Aula

Ao final desta aula você vai ter um backend mínimo de IA rodando: um endereço HTTP que recebe uma pergunta, chama o modelo e devolve a resposta — inclusive em pedaços, do jeito que um chat de verdade faz. É a primeira peça "de produto" da trilha.

## 💡 Conceito Intuitivo

Pense num balcão de farmácia.

O cliente chega, faz o pedido e recebe. Ele não entra no estoque, não vê o farmacêutico consultando o sistema, não sabe quantas pessoas trabalharam. Só existe uma coisa: o balcão, com regras claras sobre o que se pode pedir.

FastAPI é o balcão. O modelo é o farmacêutico no fundo. Seu trabalho é definir **o que o balcão aceita** e **o que ele devolve**.

## 📚 Explicação Técnica

### Desmontando os termos

**FastAPI** é uma biblioteca Python para criar APIs HTTP. Você declara uma função e ela vira um endpoint. Ele gera documentação automática em `/docs` — o que ajuda muito a testar.

**Rota** é a combinação de método + caminho: `POST /perguntar`. A função ligada a ela é chamada quando alguém faz esse pedido.

**Modelo de entrada (Pydantic)** descreve o corpo esperado. Se o cliente mandar um campo faltando, o FastAPI devolve `422` automaticamente — você não escreve validação manual.

**Streaming** é devolver a resposta aos poucos. Em vez de esperar o modelo terminar (o que pode levar 20 s), você envia cada pedaço assim que chega. O navegador mostra o texto crescendo. É o que a ADSU faz com SSE.

**Servidor de desenvolvimento** (`uvicorn`) é quem fica escutando a porta. Em produção, ele roda atrás de um proxy. Em casa, `127.0.0.1` basta — e é mais seguro que abrir para a rede.

### 🧾 Glossário do módulo

- **FastAPI:** biblioteca para criar APIs HTTP em Python.
- **Rota:** método + caminho que dispara uma função.
- **Pydantic:** biblioteca de validação de dados por tipo.
- **Streaming:** enviar a resposta em pedaços.
- **Uvicorn:** servidor que hospeda a aplicação.
- **`127.0.0.1`:** endereço local; só a sua máquina acessa.

## 💻 Código Comentado

```python
# app.py — execute com: uvicorn app:app --reload
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import asyncio

app = FastAPI(title="Meu primeiro backend de IA")


class Pergunta(BaseModel):
    # min_length evita pergunta vazia; Field documenta o campo
    texto: str = Field(..., min_length=3, description="Pergunta do usuário")


@app.get("/health")
async def health() -> dict:
    """Rota de saúde: serve para saber se o servidor está de pé."""
    return {"status": "ok"}


@app.post("/perguntar")
async def perguntar(pergunta: Pergunta) -> dict:
    """Resposta de uma vez só (sem streaming)."""
    # Aqui entraria a chamada real ao modelo. Simulamos para o exemplo rodar.
    return {"resposta": f"Você perguntou: {pergunta.texto}", "modelo": "simulado"}


@app.post("/perguntar-stream")
async def perguntar_stream(pergunta: Pergunta):
    """Resposta em pedaços, no formato SSE."""
    async def gerar():
        for palavra in f"Você perguntou: {pergunta.texto}".split():
            yield f"data: {palavra} \n\n"
            await asyncio.sleep(0.1)  # simula o modelo "pensando"
        yield "data: [DONE]\n\n"

    return StreamingResponse(gerar(), media_type="text/event-stream")
```

## 📤 Output Esperado

Chamando a rota simples:

```bash
curl -X POST http://127.0.0.1:8000/perguntar \
  -H 'Content-Type: application/json' \
  -d '{"texto": "o que é RAG?"}'
```

```json
{"resposta": "Você perguntou: o que é RAG?", "modelo": "simulado"}
```

Chamando com campo faltando, o FastAPI já responde:

```json
{"detail": [{"type": "missing", "loc": ["body", "texto"], "msg": "Field required"}]}
```

E `/docs` mostra todos os endpoints com botão de testar.

## 🧪 Exercício Guiado

1. Crie o arquivo `app.py` com as três rotas acima.
2. Instale e rode: `pip install fastapi uvicorn` e `uvicorn app:app --reload`.
3. Abra `http://127.0.0.1:8000/docs` e teste `/perguntar` com uma pergunta curta.
4. Depois envie `{"texto": "oi"}` e observe o `422`.

Dica: `422` é validação; `200` é sucesso. Anote a diferença que você viu.

## 🏆 Exercício Independente

Adicione uma rota `POST /classificar` que recebe um texto e devolve `{"categoria": ...}` entre três opções fixas (simule a classificação com uma regra simples). Depois:

- defina um `BaseModel` de entrada com validação;
- defina um `BaseModel` de saída com as chaves fixas;
- teste o caso de texto vazio.

Critério de sucesso: texto vazio devolve `422` (ou uma categoria `indefinida` documentada), e a saída sempre tem a mesma chave.

## 🔄 Revisão Rápida

- **Lembre que** FastAPI transforma função em endpoint.
- **Use** Pydantic para validar entrada sem escrever `if` para tudo.
- **Evite** responder de uma vez quando a espera é longa: use streaming.
- **Pense** em `/health` como o primeiro teste de qualquer deploy.
- **Prefira** `127.0.0.1` em desenvolvimento.

### 🃏 Flashcards

- **P: O que o FastAPI faz quando falta um campo obrigatório?** R: Devolve `422` automaticamente.
- **P: Para que serve streaming?** R: Mostrar a resposta enquanto ela é gerada, reduzindo a espera percebida.
- **P: O que é uma rota?** R: Um método HTTP + caminho que dispara uma função.

## ➡️ Próximo Passo

Com o backend de pé, falta combinar o formato dos dados que entram e saem — o que garante que o sistema continue funcionando quando o modelo mudar. Próxima aula: contratos e JSON Schema.

Quer o mergulho? `01-fundamentals/04-fastapi`.
