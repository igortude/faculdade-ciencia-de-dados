## 🎯 Objetivo da Aula

Ao final desta aula você vai conseguir explicar, em uma frase e sem jargão, o que um Engenheiro de IA faz — e por que ele não é a mesma pessoa que o Cientista de Dados. Isso importa porque quase todo anúncio de vaga de "IA" mistura três profissões diferentes, e saber qual é qual muda o que você precisa estudar.

## 💡 Conceito Intuitivo

Pense num restaurante.

O **Cientista de Dados** é quem pesquisa ingredientes: testa combinações, mede o que funciona, descobre uma receita nova. Ele trabalha com experimentos e planilhas, e o resultado do trabalho dele é uma descoberta — muitas vezes um caderno de receitas que ninguém sabe se vai virar prato.

O **Engenheiro de Machine Learning** é quem constrói a cozinha industrial: forno, esteira, controle de temperatura. Ele pega o modelo e faz ele rodar em escala, sem cair.

O **Engenheiro de IA** é o chef que monta o prato final para o cliente. Ele não planta o trigo nem constrói o forno: ele usa modelos prontos (os "ingredientes") e garante que, às 20h, com o restaurante lotado, todo prato saia igual e no tempo certo.

A diferença que mais confunde: o chef não inventa o sabor do zero. Ele **orquestra** ingredientes que já existem.

## 📚 Explicação Técnica

### Desmontando os termos

**Engenheiro de IA** é um engenheiro de software especializado em usar modelos de IA — principalmente LLMs — como componentes de um produto. A palavra-chave é *componente*: o modelo é uma peça, não o produto inteiro.

Repare no contraste que define a profissão:

- Um modelo de IA é **probabilístico**: a mesma pergunta pode gerar respostas diferentes.
- Um produto precisa ser **determinístico**: o botão "pagar" não pode às vezes cobrar duas vezes.

O trabalho do Engenheiro de IA é exatamente essa ponte: pegar algo incerto e entregar algo confiável. Ele faz isso com três apoios:

1. **Fluência em modelos** — saber como o modelo "pensa", quando ele erra, como pedir em formato fixo (JSON), quando usar um modelo rápido e barato ou um lento e caro.
2. **Arquitetura de sistemas** — busca em documentos (RAG), agentes que usam ferramentas, cache, observabilidade. Em uma frase: o que existe *em volta* do modelo para ele não falhar sozinho.
3. **Engenharia de produção** — Python limpo, API, testes, deploy, logs. Sem isso, é só um protótipo bonito que quebra na primeira segunda-feira.

### O que ele NÃO é

- **Não é quem treina o modelo do zero.** Treinar um LLM custa milhões de dólares. Ele *usa* modelos prontos.
- **Não é cientista de dados.** O cientista investiga dados e constrói modelos estatísticos; o engenheiro de IA entrega software rodando.
- **Não é "pessoa que escreve prompts".** Prompt é uma das ferramentas, não a profissão. Quem só escreve prompts não responde por um sistema em produção.

### 🧾 Glossário do módulo

- **LLM:** modelo de linguagem grande — o programa que conversa com você (ChatGPT, Gemini, Claude).
- **Modelo probabilístico:** dá respostas que variam; não é uma calculadora.
- **Determinístico:** faz sempre a mesma coisa com a mesma entrada.
- **Orquestrar:** coordenar várias peças para trabalharem juntas.
- **RAG:** técnica em que o modelo consulta documentos antes de responder.
- **Produção:** o sistema rodando de verdade, com usuários, e não só no seu computador.

## 💻 Código Comentado

Este é o coração da profissão em poucas linhas: pedir duas vezes a mesma coisa e ver que a resposta muda.

```python
# Uma chamada de modelo de IA não é uma função matemática.
# A mesma pergunta pode voltar com texto diferente — isso é o "probabilístico".
resposta_1 = perguntar_ao_modelo("Explique o que é um cachorro em 5 palavras")
resposta_2 = perguntar_ao_modelo("Explique o que é um cachorro em 5 palavras")

print(resposta_1)
print(resposta_2)
print("São iguais?", resposta_1 == resposta_2)
```

## 📤 Output Esperado

```
Animal doméstico leal e companheiro
Cachorro: mamífero doméstico, leal, brincalhão
São iguais? False
```

O ponto não é o texto exato — ele muda a cada execução. O ponto é a última linha: `False`. É essa instabilidade que o Engenheiro de IA precisa domar.

## 🧪 Exercício Guiado

Leia as três tarefas abaixo e classifique cada uma como **Cientista de Dados**, **Engenheiro de ML** ou **Engenheiro de IA**. Escreva só a classificação e uma frase justificando.

1. "Investigar se o preço do aluguel depende mais do bairro ou do tamanho do imóvel."
2. "Colocar um modelo de previsão de demanda para rodar 24h por dia, com monitoramento de queda de qualidade."
3. "Construir um atendente virtual que consulta a base de produtos da empresa antes de responder ao cliente."

Dica: pergunte-se "o entregável é uma descoberta, uma infraestrutura ou um produto?"

## 🏆 Exercício Independente

Escreva, com suas palavras e sem copiar desta aula, a definição de Engenheiro de IA em no máximo duas frases. Depois, procure um anúncio real de vaga com "AI Engineer" no título e responda:

- Quais dos três pilares (modelos, sistemas, engenharia) aparecem mais no anúncio?
- O anúncio pede treinar modelo do zero? Se sim, é uma vaga de Engenheiro de IA ou de outra coisa?

Critério de sucesso: sua definição menciona a palavra "sistema" ou "produto", e não menciona "treinar modelo do zero".

## 🔄 Revisão Rápida

- **Lembre que** o Engenheiro de IA usa modelos prontos; ele não treina o modelo do zero.
- **Use** a tríade modelos + sistemas + engenharia para não se perder no que estudar.
- **Evite** confundir com Cientista de Dados: o entregável daquele é uma descoberta; o seu é software rodando.
- **Pense** sempre na ponte probabilístico → determinístico.
- **Desconfie** de vaga que pede "escrever prompts" como tarefa principal.

### 🃏 Flashcards

- **P: O que um Engenheiro de IA entrega?** R: Um sistema ou produto rodando, que usa modelos de IA como componentes.
- **P: Qual a diferença central entre modelo e produto?** R: O modelo é probabilístico; o produto precisa ser determinístico e confiável.
- **P: Quais são os três pilares?** R: Fluência em modelos, arquitetura de sistemas e engenharia de produção.

## ➡️ Próximo Passo

Agora que você sabe qual é o trabalho, o próximo passo é entender o material com que ele trabalha: o modelo. Na próxima aula você vai ver como um LLM "pensa" — tokens, janela de contexto e por que ele alucina — sem precisar de matemática.

Se quiser já espiar o material original (bem mais avançado, sem didática para iniciante), ele está no roadmap público: `01-fundamentals/01-ai-engineer-profession`.
