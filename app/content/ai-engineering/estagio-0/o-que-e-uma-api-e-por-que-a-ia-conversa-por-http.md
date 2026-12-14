## 🎯 Objetivo da Aula

Ao final desta aula você vai entender o que é uma API, o que significam os códigos 200, 404 e 401, e por que "a IA conversa por HTTP". Isso importa porque todo sistema de IA que você vai construir envia e recebe dados por esse caminho — inclusive a ADSU falando com o modelo.

## 💡 Conceito Intuitivo

Pense num restaurante com atendimento por campainha.

Você não entra na cozinha. Você aperta um botão, faz o pedido por um canal combinado ("uma pizza marguerita"), e recebe uma resposta ("pedido 42 confirmado"). Se pedir algo que não existe, recebe "não temos esse prato". Se tentar pedir sem ser cliente, recebe "você não tem cadastro".

API é essa campainha. Ela define **o que você pode pedir**, **como pedir** e **o que volta**. A cozinha (o servidor) fica fechada; você só conversa pelo balcão.

O detalhe importante: a cozinha não te conhece. Toda informação que ela precisa tem que estar no pedido. É por isso que uma API é "sem estado" — cada pedido começa do zero, e você reenvia o contexto sempre.

## 📚 Explicação Técnica

### Desmontando os termos

**API** (Application Programming Interface) é um conjunto de endereços e regras para um programa conversar com outro. Não é uma tela: é um contrato.

**HTTP** é o idioma dessa conversa. Cada pedido tem:

- um **método**: `GET` (buscar), `POST` (criar/enviar), `DELETE` (apagar);
- um **endereço** (URL): `https://api.loja.com/produtos/42`;
- **cabeçalhos**: metadados, como `Authorization: Bearer <chave>`;
- às vezes um **corpo**: os dados enviados (geralmente JSON).

**Código de status** é o resultado, em três dígitos:

- `2xx` deu certo — `200` ok, `201` criado;
- `4xx` o pedido está errado — `400` malformado, `401` sem autorização, `404` não existe, `429` pediu demais;
- `5xx` o servidor quebrou — `500` erro interno, `503` indisponível.

**Chave de API** é a sua identidade no balcão. Sem ela, o servidor não sabe quem está pedindo — e cobra ou recusa.

### Por que a IA conversa por HTTP

Quando você usa um chat, a tela é só a fachada. Por trás, o navegador faz um `POST` para o servidor com sua mensagem, o servidor chama a API do modelo, recebe a resposta em pedaços (*streaming*) e devolve para a tela. Cada "token" que aparece é um pedaço de resposta chegando por HTTP.

Na ADSU acontece exatamente isso: a interface chama `POST /api/lesson/generate`, e o servidor devolve a aula em pedaços no formato SSE (Server-Sent Events) — que é HTTP mantendo a conexão aberta.

### 🧾 Glossário do módulo

- **API:** contrato que permite dois programas conversarem.
- **HTTP:** o idioma da conversa na web.
- **Endpoint:** um endereço específico da API (ex: `/produtos`).
- **Status code:** número que resume o resultado do pedido.
- **Header:** metadado do pedido, como a autorização.
- **JSON:** formato de dados em texto, com chaves e valores.
- **SSE:** forma de enviar dados em pedaços por uma conexão HTTP aberta.

## 💻 Código Comentado

```python
import json
import urllib.request
import urllib.error

# Toda chamada de API tem: método, URL, cabeçalhos e (às vezes) corpo.
url = "https://api.exemplo.com/v1/mensagens"
corpo = json.dumps({"texto": "Olá, tudo bem?"}).encode("utf-8")
cabecalhos = {
    "Content-Type": "application/json",
    "Authorization": "Bearer SUA_CHAVE_AQUI",  # identifica quem está pedindo
}

pedido = urllib.request.Request(url, data=corpo, headers=cabecalhos, method="POST")

try:
    with urllib.request.urlopen(pedido, timeout=10) as resposta:
        print("Status:", resposta.status)          # 200 significa sucesso
        print("Resposta:", resposta.read().decode("utf-8"))
except urllib.error.HTTPError as erro:
    # 401 = chave errada | 404 = endereço errado | 429 = pediu demais
    print("Falhou com status:", erro.code)
    print("Motivo:", erro.read().decode("utf-8"))
```

## 📤 Output Esperado

Com uma chave válida e endereço correto:

```
Status: 200
Resposta: {"resposta": "Tudo bem! Como posso ajudar?"}
```

Com o endereço errado, o mesmo código imprime:

```
Falhou com status: 404
Motivo: {"erro": "endpoint não encontrado"}
```

O código é o mesmo. O que muda é o status — e é por isso que ler o status é a primeira coisa a fazer quando algo não funciona.

## 🧪 Exercício Guiado

Para cada situação, escreva o código de status mais provável e uma frase de explicação:

1. Você chamou a API sem a chave de acesso.
2. Você pediu `/produtos/999` e esse produto não existe.
3. Você fez 500 pedidos em um minuto e recebeu um aviso para desacelerar.
4. Deu tudo certo e o recurso foi criado.

Dica: os três primeiros começam com 4.

## 🏆 Exercício Independente

Escolha uma API pública qualquer (por exemplo, a de clima ou a do GitHub) e responda, consultando a documentação:

- Qual é o endpoint para buscar um dado?
- Precisa de chave? Se sim, como ela é enviada?
- Qual status ela devolve quando o recurso não existe?

Critério de sucesso: você identifica método, URL, se há autenticação e um status de erro — sem precisar rodar código.

## 🔄 Revisão Rápida

- **Lembre que** API é contrato, não tela.
- **Use** o status code como primeiro diagnóstico: 2xx ok, 4xx culpa do pedido, 5xx culpa do servidor.
- **Evite** colocar chave de API no código: use variável de ambiente.
- **Pense** que a API não tem memória; reenvie o contexto necessário.
- **Saiba** que streaming é a mesma conexão HTTP entregando pedaços.

### 🃏 Flashcards

- **P: O que é um endpoint?** R: Um endereço específico de uma API, como `/produtos`.
- **P: O que significa 401?** R: O pedido não foi autorizado — falta ou está errada a identificação.
- **P: O que significa 404?** R: O recurso pedido não existe naquele endereço.
- **P: Por que não guardar a chave de API no código?** R: Porque ela vaza junto com o repositório; o lugar certo é variável de ambiente.

## ➡️ Próximo Passo

Você já sabe como os programas conversam. Falta combinar **o formato** da conversa — e é aí que entra JSON com contrato. Na próxima aula: como fazer a IA responder em formato fixo, para que um programa consiga ler a resposta sem adivinhar.

O material original trata disso em `01-fundamentals/04-fastapi`, já assumindo que você sabe construir uma API.
