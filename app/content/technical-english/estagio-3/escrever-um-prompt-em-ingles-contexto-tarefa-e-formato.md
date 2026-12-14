## 🎯 Objetivo da Aula

Ao final desta aula você vai escrever um prompt em inglês com três partes explícitas: **contexto** (o que o modelo precisa saber), **tarefa** (o que ele deve fazer) e **formato** (como a resposta deve sair). Vai também reconhecer os verbos e as palavras de formato que fazem a diferença entre uma resposta útil e um texto genérico.

## 💡 Conceito Intuitivo

Pense em pedir um sanduíche no balcão.

- "Quero um sanduíche" → você recebe qualquer coisa.
- "Quero um sanduíche de frango, sem cebola, para viagem" → você recebe o que queria.

A segunda frase tem **contexto** (é para viagem, é de frango), **tarefa** (montar o sanduíche) e **formato** (para levar). Prompt é isso: pedir com as três informações juntas, na ordem em que a pessoa da cozinha precisa ouvir.

## 📚 Explicação Técnica

### A estrutura de quatro linhas

Um prompt técnico em inglês costuma ter quatro blocos, nesta ordem:

```text
1. Role / context   -> quem responde e o que precisa saber
2. Task             -> o que fazer (um verbo só)
3. Constraints      -> limites (o que não fazer, tamanho, idioma)
4. Format           -> como a resposta deve sair
```

Exemplo completo:

```text
You are a technical writer.            # papel
Summarize the text below in 3 bullets. # tarefa + formato
Use simple English, no jargon.         # restrição
Text: ...
```

→ *Você é um redator técnico. Resuma o texto abaixo em 3 marcadores. Use inglês simples, sem jargão.*

### Os verbos que você vai usar

| Inglês | Tradução | Quando usar |
|---|---|---|
| `Summarize` | resuma | encurtar sem perder o essencial |
| `Extract` | extraia | tirar dados específicos |
| `Rewrite` | reescreva | mudar o tom ou simplificar |
| `Translate` | traduza | mudar de idioma |
| `List` | liste | itens separados |
| `Explain` | explique | ensinar o conceito |
| `Compare` | compare | diferenças e semelhanças |
| `Classify` | classifique | colocar em categorias |

Na frase, o verbo vem **primeiro** e o objeto logo depois:

- `Summarize the text in 3 bullets.` → *Resuma o texto em 3 marcadores.*
- `Extract the names from the JSON.` → *Extraia os nomes do JSON.*
- `Explain the error in simple English.` → *Explique o erro em inglês simples.*

Um erro comum: pedir duas tarefas num verbo só. "Summarize and translate" costuma virar uma coisa pela metade. Escolha **uma** tarefa principal.

### As palavras de formato

| Inglês | Efeito na resposta |
|---|---|
| `as JSON` | sai em JSON válido |
| `as a bullet list` | lista com marcadores |
| `in 3 sentences` | no máximo 3 frases |
| `in Brazilian Portuguese` | idioma da resposta |
| `one word only` | uma palavra |
| `do not add explanations` | sem comentário extra |

`Do not add explanations` é o par de `as JSON`: sem ele, o modelo costuma colocar texto antes e depois do JSON — e o seu `json.loads()` quebra. (Você já viu isso na aula de JSON e saídas estruturadas.)

### A diferença entre "pedir" e "pedir bem"

Ruim:

```text
Tell me about this error.
```

Bom:

```text
You are a Python teacher. A beginner got this error:
"ValueError: invalid literal for int() with base 10: '1,5'"
Explain the cause in 2 sentences, in Brazilian Portuguese, without giving the fixed code.
```

O segundo tem papel, contexto (o erro), tarefa (explicar a causa), restrições (2 frases, português, sem código pronto).

### 🧾 Glossário do módulo

- **Prompt:** texto enviado ao modelo.
- **Context:** informação que o modelo precisa para responder bem.
- **Task:** a ação pedida.
- **Constraint:** limite ou proibição.
- **Format:** forma da resposta (JSON, lista, tamanho).
- **Role:** o papel que o modelo assume ("you are a ...").

## 💻 Código Comentado

O prompt como texto, com a leitura de cada bloco ao lado:

```text
# PAPEL
You are a support agent for a data team.

# CONTEXTO
A user ran the script and got: "KeyError: 'email'".
The user is a beginner and speaks Portuguese.

# TAREFA (um verbo)
Explain what happened.

# RESTRIÇÕES
Use simple words. Do not write the corrected code.

# FORMATO
Answer in 3 sentences, in Brazilian Portuguese.
```

```text
# A LEITURA, EM PORTUGUÊS
1. O modelo assume o papel de suporte de um time de dados.
2. Sabe qual erro apareceu e que o usuário é iniciante.
3. A tarefa é explicar (não corrigir).
4. Não pode entregar código pronto.
5. A resposta tem no máximo 3 frases, em português.
```

## 📤 Output Esperado

Um prompt assim devolve algo como:

```text
O dicionário que o seu código consultou não tem a chave "email".
Isso costuma acontecer quando o dado vem com outro nome ou quando falta preencher esse campo.
Antes de buscar, confira as chaves disponíveis com `print(dados.keys())`.
```

Resposta curta, no idioma certo, sem código pronto — porque o prompt disse exatamente isso.

## 🧪 Exercício Guiado

Reescreva cada pedido vago em um prompt com as quatro partes. **Responda em inglês** e mantenha cada bloco em uma linha.

1. `Explain this error.`
2. `Summarize this text.`
3. `Translate this.`

Exemplo de resposta para (1):

```text
Role: You are a Python teacher.
Context: The error is "ValueError: invalid literal for int() with base 10: '1,5'".
Task: Explain the cause.
Constraints: 2 sentences, no fixed code.
Format: Brazilian Portuguese.
```

## 🏆 Exercício Independente

Escolha uma tarefa real sua (resumir um artigo, extrair campos de um e-mail, explicar um trecho de doc) e escreva o prompt completo **em inglês** com os quatro blocos. Depois rode em um modelo e compare com o que você recebia antes, quando pedia "em uma frase só".

Critério de sucesso: a resposta vem no formato que você pediu **sem você precisar pedir de novo**. Se precisou, faltou uma restrição — anote qual.

## 🔄 Revisão Rápida

- **Dê** papel, contexto, tarefa e formato — nesta ordem.
- **Use** um verbo por tarefa; não empilhe "summarize and translate".
- **Diga** o formato (`as JSON`, `in 3 sentences`, `do not add explanations`).
- **Restrinja** o que não quer (código pronto, jargão, texto extra).
- **Teste** e ajuste: prompt é contrato, não frase mágica.

### 🃏 Flashcards

- **P: Quais são as quatro partes de um prompt técnico?** R: Papel, contexto, tarefa e formato (com restrições).
- **P: Por que pedir `as JSON` não basta?** R: Sem `do not add explanations`, o modelo coloca texto em volta e o JSON quebra.
- **P: Quantas tarefas por prompt?** R: Uma principal; empilhar tarefas piora as duas.
- **P: O que faz uma resposta vir em português?** R: Dizer o idioma no formato (`in Brazilian Portuguese`).

## ➡️ Próximo Passo

Você já escreve pedidos claros. Falta o texto que todo time técnico precisa ler: o relato de bug. Na próxima aula: sintoma, passos para reproduzir e o que era esperado — em inglês, no formato que um mantenedor entende.
