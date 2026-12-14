## 🎯 Objetivo da Aula

Ao final desta aula você vai conseguir abrir a documentação de uma ferramenta de IA, em inglês, e sair com uma decisão: **o que eu preciso fazer, com qual informação, e o que é só aviso**. Sem traduzir palavra por palavra e sem abrir o tradutor a cada linha.

Isso importa porque toda ferramenta de IA que você vai usar (API de modelo, biblioteca, banco vetorial) tem a documentação em inglês — e ela é curta. O problema não é o tamanho: é não saber onde olhar.

## 💡 Conceito Intuitivo

Pense num cardápio de restaurante no exterior.

Você não precisa entender cada palavra do cardápio para pedir. Precisa de três coisas:

1. **O que é o prato** (frango, massa, peixe);
2. **Quanto custa** (o número);
3. **O aviso** ("contains nuts" = contém castanhas).

O resto — a história do chef, a origem do molho — é enfeite. Se você traduzir o enfeite primeiro, chega o garçom e você ainda não pediu.

Documentação funciona igual: toda frase tem uma **ação** (faça isso), um **objeto** (neste lugar) e, às vezes, uma **condição** (antes disso, se aquilo). O resto é contexto.

## 📚 Explicação Técnica

### A estrutura de uma frase de documentação

Documentação técnica em inglês usa frases curtas, quase sempre no **imperativo** (ordem). O esqueleto é:

> **verbo** + **objeto** + **condição**

Veja como isso aparece na prática:

- `Set the API key before running the script.`
  → *Defina a chave da API antes de rodar o script.*
  Verbo: **Set** (defina) · objeto: **the API key** · condição: **before running**.

- `Returns the model's response as a string.`
  → *Retorna a resposta do modelo como texto.*
  Verbo: **Returns** (retorna) · objeto: **the response** · formato: **as a string**.

- `If the request fails, retry after 60 seconds.`
  → *Se o pedido falhar, tente de novo depois de 60 segundos.*
  Condição: **If the request fails** · ação: **retry**.

- `This parameter is optional and defaults to 1024.`
  → *Este parâmetro é opcional e o padrão é 1024.*
  `optional` = pode ignorar · `defaults to` = o que acontece se você ignorar.

- `Note: the key must be set in the environment.`
  → *Aviso: a chave precisa estar nas variáveis de ambiente.*
  `Note` é aviso, não passo — mas este muda a sua decisão.

### As palavras que mudam a decisão

Você não precisa de todo o vocabulário. Precisa reconhecer as palavras que **mudam o que você faz**:

| Inglês | O que significa na doc |
|---|---|
| `required` / `optional` | obrigatório / opcional |
| `default` | o que acontece se você não escolher |
| `before` / `after` | ordem das coisas |
| `if` / `unless` | condição (unless = "a menos que") |
| `returns` / `raises` | o que sai de bom / o erro que pode sair |
| `note` / `warning` | aviso: leia, mas não é passo |
| `e.g.` / `i.e.` | por exemplo / ou seja |

### Como ler em três passadas

1. **Primeira passada (10 segundos):** leia só os títulos e as palavras da tabela acima. Descubra *onde* está o que você quer.
2. **Segunda passada:** leia o parágrafo inteiro **sem parar** nas palavras desconhecidas. Marque no máximo duas.
3. **Terceira passada:** traduza só as duas marcadas. Se a frase continuar sem sentido, o problema é a estrutura, não o vocabulário — volte ao esqueleto verbo + objeto + condição.

### 🧾 Glossário do módulo

- **Documentation (doc):** manual de uso de uma ferramenta.
- **Required:** obrigatório; sem isso não funciona.
- **Optional:** opcional; funciona sem.
- **Default:** valor padrão, usado quando você não escolhe.
- **Returns:** o que a função devolve quando dá certo.
- **Raises:** o erro que a função lança quando algo dá errado.
- **Note / Warning:** aviso; não é instrução.
- **e.g.:** por exemplo (*for example*).

## 💻 Código Comentado

Não é código de programa: é um trecho de documentação, com a leitura ao lado. O comentário mostra **o que fazer com cada linha**.

```text
# TRECHO DE DOC (como aparece)
Create a client and pass your API key.             # ação: criar cliente + chave
The key is required; keep it in an environment     # obrigatório + aviso de segurança
variable, never in the code.
By default, requests time out after 30 seconds.    # padrão: 30 s
You can override it with the timeout parameter.    # como mudar: parâmetro timeout
If the request fails, the client raises a          # erro possível: exceção
TimeoutError.
```

```text
# A MESMA LEITURA, EM PORTUGUÊS
1. Criar o cliente passando a chave da API.
2. A chave é obrigatória e fica em variável de ambiente (nunca no código).
3. O padrão é 30 segundos de espera.
4. Para mudar, use o parâmetro `timeout`.
5. Se estourar o tempo, o cliente lança `TimeoutError`.
```

Repare que a tradução não é palavra por palavra: é **decisão por decisão**.

## 📤 Output Esperado

Depois de ler o trecho acima, você deve conseguir responder três perguntas sem reler:

```text
O que eu preciso ter?         -> API key (obrigatória, em variável de ambiente)
O que acontece se eu não disser nada? -> timeout de 30 segundos
O que eu faço se der erro?    -> tratar TimeoutError (ou aumentar o timeout)
```

Se você respondeu as três, a leitura funcionou. Se travou em "override", o problema era vocabulário — e "override" aqui significa só "substituir o padrão".

## 🧪 Exercício Guiado

Leia as três frases abaixo e responda **em português**, mas cite entre parênteses a palavra em inglês que decidiu a resposta.

1. `The batch size is optional and defaults to 10.`
   O que você faz se não quiser escolher nada?

2. `Call close() before opening a new connection.`
   Qual é a ordem correta das duas ações?

3. `This method raises a ValueError if the text is empty.`
   O que pode acontecer se você mandar texto vazio?

Dica: procure primeiro o verbo, depois a condição (`if`, `before`, `defaults`).

## 🏆 Exercício Independente

Escolha uma página de documentação em inglês de uma ferramenta de IA (por exemplo a doc da API de um modelo, ou a do ChromaDB) e preencha esta grade com **no máximo uma linha por item**:

- **Ferramenta e página:**
- **O que ela pede para você fazer (verbo + objeto):**
- **O que é obrigatório e o que é opcional:**
- **Qual é o padrão (default):**
- **Uma palavra que você não sabia e o que ela decide:**

Critério de sucesso: você preenche os cinco itens **sem ter traduzido a página inteira** — só os trechos que mudam a sua decisão.

## 🔄 Revisão Rápida

- **Leia** primeiro os títulos e as palavras que mudam a decisão (required, default, if, returns).
- **Procure** o esqueleto: verbo + objeto + condição.
- **Traduza** no máximo duas palavras por parágrafo; o resto se resolve pelo contexto.
- **Separe** aviso (`note`, `warning`) de instrução (imperativo).
- **Evite** traduzir a página inteira antes de saber o que você quer dela.

### 🃏 Flashcards

- **P: O que `default` quer dizer na documentação?** R: O valor ou comportamento usado quando você não escolhe nada.
- **P: `raises` indica o quê?** R: O erro que a função lança quando algo dá errado.
- **P: Qual é o esqueleto de uma frase de doc?** R: Verbo (ação) + objeto + condição.
- **P: O que fazer com uma palavra desconhecida?** R: Marcar e seguir; traduzir só depois, no máximo duas por parágrafo.

## ➡️ Próximo Passo

Você já sabe achar a decisão dentro de uma frase. Na próxima aula: as palavras que **se repetem em toda documentação de IA** — model, prompt, token e batch — e por que elas mudam de sentido dependendo da frase.
