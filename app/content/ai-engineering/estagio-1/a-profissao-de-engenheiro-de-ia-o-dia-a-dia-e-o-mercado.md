## 🎯 Objetivo da Aula

Ao final desta aula você vai saber o que um Engenheiro de IA faz num dia comum, quais são os três pilares que o mercado cobra e como se parece um portfólio que convence. É a aula que troca "quero trabalhar com IA" por "sei o que preciso mostrar".

## 💡 Conceito Intuitivo

Pense num arquiteto.

Ele não fabrica o cimento, não inventa a física do concreto e não constrói cada parede com as próprias mãos. Mas ele responde pelo prédio inteiro: se a escada não cabe, se a estrutura cede, se o cliente não entende a planta — o problema é dele.

O Engenheiro de IA é o arquiteto do sistema de IA. Os modelos são o cimento: já existem, são padronizados e ele compra pronto. O que ele desenha é a estrutura em volta — o que acontece quando o modelo erra, como o custo se mantém, como o usuário recebe a resposta.

O mercado não paga pelo cimento. Paga pelo prédio.

## 📚 Explicação Técnica

### Desmontando os termos

O consenso da área (e o roadmap que baseia esta trilha) organiza a profissão em três pilares:

**Pilar 1 — Fluência em modelos.** Não é saber a matemática do Transformer. É saber como o modelo "pensa" e como controlá-lo: pedir em formato fixo, escolher entre um modelo rápido e barato e um lento e caro, saber quando o problema é de contexto e quando é de treino. O modelo é tratado como componente de software.

**Pilar 2 — Arquitetura de sistemas.** É o que separa demo de produto: busca em documentos (RAG), agentes que usam ferramentas, cache para economizar, observabilidade para descobrir por que a resposta saiu errada. Incerteza é tratada como característica do sistema, não como bug isolado.

**Pilar 3 — Engenharia de produção.** Python limpo, API, testes, container, deploy, segredos fora do código. Sem esse pilar, o sistema só funciona na sua máquina.

### O dia a dia, sem romantismo

Uma semana real costuma ter:

- ler log e descobrir que 8% das respostas vieram vazias porque o modelo recusou;
- ajustar um prompt e comparar 50 casos antes e depois, para não "melhorar" quebrando outra coisa;
- reduzir custo trocando o modelo em uma tarefa que não precisava do caro;
- explicar para alguém de produto por que "só pedir melhor" não resolve;
- escrever teste para uma saída que varia.

Pouco glamour, muita decisão. Quem gosta de resolver quebra-cabeça se dá bem.

### O que o mercado cobra de quem está entrando

Para júnior, não se exige ter treinado modelo. Exige-se:

1. Um projeto que rode de verdade, com README explicando as decisões.
2. Capacidade de explicar um trade-off (por que RAG e não fine-tuning, por que aquele modelo).
3. Código que outra pessoa consegue rodar.

Currículo com "fiz um curso" perde para portfólio com "construí um assistente que consulta X documentos e reduzi o custo em Y".

### 🧾 Glossário do módulo

- **Pilar:** área de competência que sustenta a profissão.
- **Trade-off:** escolha em que você ganha de um lado e perde do outro.
- **Observabilidade:** capacidade de enxergar o que o sistema fez e por quê.
- **Portfólio:** conjunto de projetos que prova competência.
- **Fine-tuning:** ajustar um modelo já treinado para um comportamento específico.
- **Júnior:** nível de entrada, em que se espera execução com supervisão.

## 💻 Código Comentado

Um "projeto de portfólio" não precisa ser grande. Precisa ser honesto e ter decisão registrada. Este é o esqueleto de um README que convence:

```python
# README.md gerado como texto — o conteúdo importa mais que o código.
readme = """
# Assistente de dúvidas sobre minha apostila

## Problema
Responder dúvidas citando o trecho exato da apostila, sem inventar.

## Decisão principal
Usei RAG em vez de fine-tuning porque o conteúdo muda toda semana.
Fine-tuning congelaria o conhecimento; RAG atualiza só reindexando.

## Como rodar
1. pip install -r requirements.txt
2. export CHAVE=... (nunca no código)
3. python app.py

## O que não funcionou
Chunk de 2000 caracteres trazia trecho irrelevante. Com 800, melhorou.

## Limitação conhecida
Se a resposta não está na apostila, o sistema diz "não encontrei" — não tenta adivinhar.
"""

print(readme)
print("Linhas:", len(readme.strip().splitlines()))
```

## 📤 Output Esperado

```
# Assistente de dúvidas sobre minha apostila

## Problema
Responder dúvidas citando o trecho exato da apostila, sem inventar.
...
Linhas: 20
```

O que impressiona não é o tamanho: é a seção "decisão principal" e a "limitação conhecida". Quem escreve isso mostra que pensa como engenheiro, não como turista.

## 🧪 Exercício Guiado

Escolha **um** dos três pilares e responda em três frases:

1. Qual tarefa do dia a dia pertence a ele?
2. Que ferramenta ou conceito você precisaria dominar?
3. Que tipo de erro acontece quando ele é negligenciado?

Dica: negligência no pilar 2 gera demo que impressiona e quebra; no pilar 3, sistema que roda só na sua máquina.

## 🏆 Exercício Independente

Pegue um anúncio real de vaga de "AI Engineer" (ou "Engenheiro de IA") e produza uma tabela de três linhas:

- o que a vaga pede;
- a qual pilar pertence;
- o que você já tem e o que falta.

Critério de sucesso: cada requisito está classificado em um pilar, e você identificou pelo menos uma lacuna concreta e estudável — não "falta experiência".

## 🔄 Revisão Rápida

- **Lembre que** o mercado paga pelo sistema, não pelo modelo.
- **Use** os três pilares para organizar o que estudar.
- **Evite** portfólio que só lista cursos: mostre decisão e limitação.
- **Pense** em trade-off como vocabulário obrigatório.
- **Saiba** que júnior não precisa treinar modelo; precisa entregar sistema que roda.

### 🃏 Flashcards

- **P: Quais são os três pilares da profissão?** R: Fluência em modelos, arquitetura de sistemas e engenharia de produção.
- **P: O que mais convence num portfólio?** R: Decisões explicadas e limitações declaradas, não quantidade de cursos.
- **P: O que é um trade-off?** R: Uma escolha em que se ganha de um lado e se perde do outro.

## ➡️ Próximo Passo

Agora que você sabe o que a profissão cobra, vamos ao material que ela manipula: o LLM em detalhe — tokens, contexto, temperatura, prompting, ferramentas e a decisão entre RAG e fine-tuning. É a aula mais densa do Bloco 1, e ela fecha a base para os módulos práticos.

Quer o mergulho? O módulo original é `01-fundamentals/01-ai-engineer-profession` — bem mais seco, mas ótimo para revisar depois.
