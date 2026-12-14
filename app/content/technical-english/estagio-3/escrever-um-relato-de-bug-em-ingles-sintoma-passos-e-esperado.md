## 🎯 Objetivo da Aula

Ao final desta aula você vai escrever um relato de bug em inglês com as quatro informações que um mantenedor precisa: **o que aconteceu** (sintoma), **como reproduzir** (passos), **o que era esperado** e **em que ambiente**. Sem "não funciona" e sem descrever a solução que você acha que existe.

## 💡 Conceito Intuitivo

Pense na consulta médica.

"Não estou bem" não ajuda o médico. "Dor de cabeça desde ontem, piora quando leio, tomei um remédio que não fez efeito" ajuda. A diferença não é o tamanho do relato: é ter **sintoma**, **quando começou**, **o que já tentou** e **o que você esperava**.

Um bug report é essa ficha. O mantenedor não estava lá quando quebrou: ele só tem o seu texto.

## 📚 Explicação Técnica

### O modelo de quatro campos

```text
1. Summary        -> uma frase: o que quebra
2. Steps          -> como reproduzir, numerado
3. Expected / Actual -> o que devia acontecer vs. o que acontece
4. Environment    -> versão, sistema, comando
```

### O vocabulário do relato

| Inglês | Tradução | Onde aparece |
|---|---|---|
| `It fails when ...` | Falha quando... | sintoma |
| `Steps to reproduce` | Passos para reproduzir | seção |
| `Expected behavior` | Comportamento esperado | seção |
| `Actual behavior` | Comportamento atual | seção |
| `I expected ... but got ...` | Eu esperava... mas recebi... | frase-chave |
| `Every time` / `Sometimes` | Sempre / Às vezes | frequência |
| `It worked before` | Funcionava antes | regressão |
| `Environment` | Ambiente | seção |
| `Stack trace` / `log` | Rastro do erro / registro | anexo |

### O tempo verbal certo

Bug report em inglês usa **presente simples** para o que acontece agora e **passado** para o que já aconteceu:

- `The script fails when the field is empty.` → *O script falha quando o campo está vazio.*
- `I ran the command and got a TimeoutError.` → *Rodei o comando e recebi um TimeoutError.*
- `It worked before the update.` → *Funcionava antes da atualização.*

Não use "I am having a problem" para tudo: diga **o que** falha, **quando** e **o que aparece**.

### Sem o quê o relato não presta

- **"It doesn't work"** — não diz o que, nem quando.
- **"Fix it"** — não é informação.
- **"Probably the database"** — palpite sem evidência atrapalha.
- **Print gigante sem contexto** — cole as 5 linhas relevantes, não 200.

### Como pedir com educação (e clareza)

- `Could you take a look at this?` → *Você poderia dar uma olhada?*
- `Is this the expected behavior?` → *Esse é o comportamento esperado?*
- `Let me know if you need more details.` → *Me avise se precisar de mais detalhes.*

Educação não substitui informação: as duas juntas.

### 🧾 Glossário do módulo

- **Bug:** defeito no software.
- **Summary:** resumo de uma frase.
- **Steps to reproduce:** passos para reproduzir.
- **Expected / Actual:** esperado / atual.
- **Environment:** versão, sistema e comando usados.
- **Regression:** algo que funcionava e parou de funcionar.
- **Log / stack trace:** registro e rastro do erro.

## 💻 Código Comentado

Um relato real, em inglês, com a leitura de cada bloco:

```text
# SUMMARY (uma frase)
The lesson page fails when the topic contains an accent.

# STEPS TO REPRODUCE
1. Open the lesson page.
2. Type "Variáveis em Python" as the topic.
3. Click "Generate".

# EXPECTED
The lesson loads and the narration starts.

# ACTUAL
The page shows a 404 error and no narration.

# ENVIRONMENT
Version 0.6.0, macOS 14, Chrome 124.

# EXTRA
It worked before the update. Console shows:
"GET /api/tts/lesson 404".
```

```text
# A LEITURA, EM PORTUGUÊS
- Sintoma: falha com tópico acentuado (uma frase).
- Reprodução: 3 passos numerados, sem explicação extra.
- Esperado: aula carrega e narração começa.
- Atual: 404 e nenhuma narração.
- Ambiente: versão, sistema, navegador.
- Extra: quando começou + a linha do log que importa.
```

## 📤 Output Esperado

Um relato assim costuma receber uma resposta direta:

```text
Thanks for the report — the topic wasn't URL-encoded.
Fixed in 0.6.1.
```

Sem perguntas de volta, porque o texto já tinha tudo. É esse o sinal de um bom relato: **o mantenedor não precisa entrevistar você**.

## 🧪 Exercício Guiado

Transforme cada reclamação vaga em **uma linha** de relato em inglês (sintoma ou esperado/atual):

1. `The audio is broken.`
2. `It was working yesterday.`
3. `I click and nothing happens.`

Exemplo de resposta para (1):

```text
Summary: The narration stops after 5 seconds when the lesson is long.
```

## 🏆 Exercício Independente

Escolha um problema real que você viu na ADSU (ou em qualquer ferramenta que você usa) e escreva o relato completo **em inglês**, com os quatro campos: Summary, Steps, Expected/Actual, Environment. Inclua no máximo 5 linhas de log.

Critério de sucesso: alguém que nunca viu o problema consegue reproduzir seguindo só os seus passos. Se precisou explicar "é que eu estava na tela X", esse passo faltou.

## 🔄 Revisão Rápida

- **Resuma** em uma frase o que quebra.
- **Numere** os passos, sem pular o que parece óbvio.
- **Diga** o esperado e o atual — não só "não funciona".
- **Informe** ambiente e versão.
- **Anexe** só o trecho de log que importa.

### 🃏 Flashcards

- **P: Quais são os quatro campos de um bug report?** R: Summary, Steps, Expected/Actual, Environment.
- **P: Que tempo verbal usar?** R: Presente para o que acontece agora; passado para o que já aconteceu.
- **P: O que não colocar no relato?** R: Palpite sem evidência e log gigante sem contexto.
- **P: Como saber se o relato está bom?** R: O mantenedor reproduz sem precisar perguntar nada.

## ➡️ Próximo Passo

Você fechou o primeiro ciclo do inglês técnico: **ler doc, ler erro e escrever**. O próximo passo é manter o hábito: escolha uma doc por semana, um erro por dia para traduzir e um relato por mês. A trilha de Engenharia de IA usa esse vocabulário o tempo todo — quando travar numa aula de lá, volte para a leitura de doc em vez de traduzir a página inteira.
