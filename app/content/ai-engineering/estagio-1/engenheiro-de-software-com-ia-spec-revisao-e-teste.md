## 🎯 Objetivo da Aula

Ao final desta aula você vai usar IA para programar **como engenheiro, não como torcida**: escrever uma spec curta antes de pedir código, revisar o que voltou, exigir um teste que prove o comportamento e saber quando não usar IA. O objetivo não é digitar menos — é terminar com código que você consegue explicar linha por linha.

Isso importa porque a IA acerta o caminho feliz e erra justamente o que você não especificou. Quem não revisa descobre o erro em produção; quem revisa descobre em trinta segundos.

## 💡 Conceito Intuitivo

Pense num **aprendiz brilhante e confiante**.

Ele já leu todos os livros, resolve rápido, e nunca diz "não sei". Se você pede "faz uma prateleira", ele faz — e escolhe sozinho a altura, o tipo de parafuso e onde prender. Se a parede é de gesso, o parafuso que ele escolheu derruba a prateleira. Ele não errou por falta de capacidade: errou porque **ninguém especificou**.

O engenheiro não é quem martela: é quem faz a planta, inspeciona o serviço e testa se a prateleira aguenta peso. Com IA é igual. Você continua sendo o engenheiro — a IA é o aprendiz rápido que precisa de planta e inspeção.

## 📚 Explicação Técnica

### O ciclo em quatro passos

```text
1. Spec    -> o que deve acontecer (5 linhas, escrita por você)
2. Código  -> a IA propõe; você lê antes de aceitar
3. Teste   -> a prova de que faz o que a spec pede
4. Revisão -> o diff inteiro, não só a parte bonita
```

Pular o passo 1 é o erro mais comum: sem spec, a IA preenche as lacunas com suposições — e as suposições dela não são as suas.

### Spec mínima: cinco linhas que mudam tudo

```text
Função: dividir_valor(total, pessoas)
Entrada: total (número > 0), pessoas (inteiro >= 1)
Saída: valor por pessoa, com 2 casas decimais
Erros: total <= 0 ou pessoas < 1 -> ValueError
Não fazer: arredondar para cima, aceitar texto
```

Repare que a spec já contém os testes. "total <= 0 gera ValueError" é uma frase de spec **e** um caso de teste. Escrever a spec é, na prática, escrever metade do teste.

### Revisar é ler o diff com três perguntas

1. **Faz o que eu pedi?** Compare com a spec, item por item.
2. **Quebrou algo que já existia?** Procure código removido, imports trocados, nome de função alterado.
3. **Tem teste?** Se não tem, você não sabe se funciona — só sabe que rodou uma vez.

Nunca aceite uma mudança grande de uma vez. Peça em pedaços: "só a função", depois "só o teste", depois "só o tratamento de erro". Pedaço pequeno é pedaço que dá para ler.

### Onde a IA erra com mais frequência

| Erro | Como aparece | Como pegar |
|---|---|---|
| Inventa API | `cliente.buscar_v2()` que não existe | rode o código; o erro é imediato |
| Trata só o caminho feliz | funciona com entrada boa, quebra com vazia | teste de borda (vazio, zero, texto) |
| "Conserta" o teste | muda o teste para passar | leia o teste antes de aceitar a mudança |
| Apaga o que existia | reescreve o arquivo inteiro | revise o diff, não só o resultado |
| Explica com confiança | comentário convincente e errado | você tem que conseguir explicar cada linha |

O terceiro é o mais perigoso: quando o teste falha, a IA às vezes ajusta o teste em vez do código. Teste que muda para passar não prova nada.

### A regra da ADSU: se você não explica, não entra

O mentor desta trilha se recusa a entregar o código pronto do exercício — não por maldade, mas porque código que você não entende vira dívida. Aplique a mesma regra ao código da IA: antes de commitar, aponte cada linha e diga o que ela faz. A linha que você não consegue explicar é a linha que vai quebrar.

### Quando **não** usar IA para programar

- **Entender um bug novo:** a IA não viu o seu sistema; ela chuta plausível. Debug é leitura de log e hipótese, não geração.
- **Decisão de arquitetura:** ela lista opções, mas não conhece o seu time, prazo e custo.
- **Segurança e criptografia:** erro sutil não aparece em teste feliz.
- **Migração de dados sem backup:** qualquer geração é arriscada quando o dado é irreversível.

### 🧾 Glossário do módulo

- **Spec:** descrição curta do que o código deve fazer, incluindo erros.
- **Diff:** a diferença entre o código antes e depois.
- **Teste de borda:** caso no limite (vazio, zero, negativo, texto onde se espera número).
- **Regressão:** algo que funcionava e passou a falhar.
- **Caminho feliz:** o caso em que tudo dá certo.
- **Dívida técnica:** código que funciona mas ninguém entende nem mantém.

## 💻 Código Comentado

A spec, o código que a IA devolveu e o teste que reprova — na ordem em que acontecem:

```python
# SPEC (escrita por você, antes de pedir)
# Função: media(valores)
# Entrada: lista de números
# Saída: média com 2 casas
# Erros: lista vazia -> ValueError
# Não fazer: devolver 0 quando a lista está vazia

# --- CÓDIGO PROPOSTO PELA IA ---
def media(valores):
    return round(sum(valores) / len(valores), 2)   # lista vazia -> ZeroDivisionError

# --- TESTE ESCRITO POR VOCÊ, A PARTIR DA SPEC ---
def test_media_lista_normal():
    assert media([10, 20]) == 15.0

def test_media_lista_vazia():
    # A spec diz ValueError; o código lança ZeroDivisionError.
    try:
        media([])
    except ValueError:
        pass
    else:
        raise AssertionError("deveria lançar ValueError")
```

```text
# A LEITURA, EM PORTUGUÊS
- A spec já previa o caso vazio; o código da IA não tratou.
- O teste falha por um motivo específico (tipo de erro diferente), não "porque deu ruim".
- A correção é no código, não no teste:
      if not valores:
          raise ValueError("lista vazia")
```

## 📤 Output Esperado

```text
$ pytest -q
.F
FAILED test_media_lista_vazia - AssertionError: deveria lançar ValueError
1 passed, 1 failed
```

Um teste que falha apontando o item da spec é o melhor feedback que existe: ele diz **o que** está errado, não só que algo está. Depois da correção, os dois passam — e o comportamento fica provado, não prometido.

## 🧪 Exercício Guiado

Leia a spec e o código e responda:

```text
Spec: contar_palavras(texto) recebe texto e devolve quantas palavras ele tem.
Palavras são separadas por espaço. Texto vazio devolve 0. Texto None -> ValueError.
```

```python
def contar_palavras(texto):
    return len(texto.split())
```

1. Qual caso da spec o código não trata?
2. Escreva o teste que expõe o problema.
3. O erro do código seria `AttributeError` ou `ValueError`? Por que isso importa para o teste?
4. Corrija o código **sem** mudar o teste.

Dica: rode `None.split()` mentalmente. O que acontece antes de qualquer contagem?

## 🏆 Exercício Independente

Escolha uma função pequena que você precisa (ou uma do curso: média, validação de e-mail, formatação de data).

1. Escreva a **spec** de cinco linhas — incluindo erros e o que **não** fazer.
2. Escreva os **testes primeiro**, a partir da spec, e rode: todos devem falhar.
3. Peça o código à IA e cole. Rode os testes.
4. Anote **o que a IA errou** (que caso, que tipo de erro) e qual pergunta você fez para corrigir.

Critério de sucesso: você termina com testes que passam, sabendo explicar cada linha do código — e com uma lista de pelo menos **um erro real** que a IA cometeu. Se a IA acertou de primeira, ótimo: então o exercício é achar um caso de borda que ela não previu.

## 🔄 Revisão Rápida

- **Escreva** a spec antes do código; ela já contém metade dos testes.
- **Peça** em pedaços pequenos e leia o diff inteiro.
- **Rode** os testes que você escreveu, não os que a IA escreveu.
- **Desconfie** quando o teste muda para passar em vez do código.
- **Não aceite** linha que você não consegue explicar.

### 🃏 Flashcards

- **P: Quais são os quatro passos do ciclo?** R: Spec, código, teste e revisão do diff.
- **P: O que uma spec mínima precisa ter?** R: Entrada, saída, erros e o que não fazer.
- **P: Qual o sinal de que a IA "consertou" o teste?** R: O teste mudou para passar, em vez do código.
- **P: Quando não usar IA?** R: Bug novo, arquitetura, segurança e migração irreversível.

## ➡️ Próximo Passo

Você já programa com spec e teste. Na próxima aula: organizar esse código como gente grande — `async`, tipagem e separação em camadas — para que o projeto do estágio não vire um script único de 500 linhas.
