## 🎯 Objetivo da Aula

Ao final desta aula você vai saber descrever a "física" de um LLM: como ele gera um token por vez, o que é janela de contexto, como temperatura e top-p controlam a criatividade, o que é prompting de verdade (zero-shot, few-shot, chain-of-thought) e quando escolher RAG em vez de fine-tuning. É a aula que faz você parar de "chutar prompt".

## 💡 Conceito Intuitivo

Volte ao jogo de completar frase. Agora imagine que o jogador tem uma **regra de aposta**.

Ele vê as próximas palavras possíveis e suas chances. Se ele for cauteloso (temperatura baixa), sempre escolhe a mais provável. Se for aventureiro (temperatura alta), às vezes escolhe a terceira ou quarta opção — e é aí que nasce tanto a criatividade quanto a besteira.

Agora imagine que ele tem **dois cadernos**: um com regras fixas (o system prompt, que diz "você é um atendente educado") e um com a conversa do momento. E imagine que ele pode **pedir ajuda externa**: consultar uma calculadora, buscar num arquivo, chamar uma API. Isso é tool calling.

Toda a engenharia de LLM é manipular esses três botões: as probabilidades, o caderno de regras e o acesso a ferramentas.

## 📚 Explicação Técnica

### Desmontando os termos

**Autoregressivo** significa: gera um token, olha para tudo que já saiu, gera o próximo. A fórmula assusta — `P(w_t | w_{t-1}, ..., w_1)` — mas ela só diz "a chance da próxima palavra depende das anteriores". O modelo é determinístico na distribuição e estocástico na escolha.

**Tokenização** usa um algoritmo chamado BPE (Byte Pair Encoding): ele aprende a juntar pedaços frequentes de texto. Por isso inglês custa menos tokens que português, e por isso números quebram de forma estranha — `9.11` pode virar `9`, `.`, `11`. É a raiz de muitos erros de matemática.

**Janela de contexto** é a memória de curto prazo, medida em tokens. Cuidado com o efeito *lost in the middle*: o modelo lembra melhor do início e do fim do que do meio. Em documento longo, coloque o essencial nas pontas.

**Temperatura** (0 a 2) achata ou afia a distribuição. **Top-p** corta a cauda: com 0.9, considera só os tokens que somam 90% de chance. Regra prática: mexa em um ou outro, não nos dois.

**Prompt engineering** não é educação; é condicionar a distribuição. Três técnicas que resolvem a maioria dos casos:

- **Zero-shot**: pedir sem exemplo.
- **Few-shot**: dar 2–3 exemplos de entrada e saída. Costuma ser o maior ganho por esforço.
- **Chain-of-thought**: pedir "pense passo a passo" antes da resposta. Ajuda em raciocínio, atrapalha em tarefas simples.

**System prompt** é a constituição do agente: persona, limites, formato. Sempre separe o que é instrução permanente do que é entrada do usuário.

**Tool calling** é o que tira o modelo da caixa: você descreve uma função em JSON, o modelo pede para executá-la, seu código executa e devolve o resultado. É a base dos agentes.

**RAG vs fine-tuning**: RAG dá acesso a conhecimento externo e atualizável (baixa alucinação, atualização imediata). Fine-tuning ensina formato, estilo ou comportamento (conhecimento fica congelado nos pesos). Para "dados da minha empresa", na grande maioria dos casos, RAG.

### 🧾 Glossário do módulo

- **Autoregressivo:** gera um token por vez, com base nos anteriores.
- **BPE:** algoritmo que divide texto em pedaços frequentes (tokens).
- **Context window:** limite de tokens que o modelo considera de uma vez.
- **Lost in the middle:** queda de atenção no meio de contextos longos.
- **Top-p:** corte que descarta os tokens menos prováveis.
- **Few-shot:** dar exemplos no prompt.
- **Chain-of-thought:** pedir raciocínio passo a passo.
- **Tool calling:** o modelo pede a execução de uma função externa.
- **Agente:** LLM que pode agir no mundo via ferramentas.
- **Fine-tuning:** ajuste dos pesos para um comportamento específico.

## 💻 Código Comentado

Este exemplo junta temperatura e top-p, em Python puro, para você ver o efeito dos dois botões.

```python
import random

# Depois de "O cliente reclamou que o produto", o modelo estima o próximo token.
distribuicao = {
    "chegou": 0.45,
    "veio": 0.25,
    "quebrado": 0.15,
    "atrasado": 0.10,
    "era": 0.05,
}

def amostrar(tabela: dict[str, float], temperatura: float = 0.7, top_p: float = 0.9) -> str:
    # 1) Temperatura: reescala as probabilidades (baixa = favorito domina)
    ajustado = {t: p ** (1 / max(temperatura, 0.01)) for t, p in tabela.items()}
    total = sum(ajustado.values())
    proporcoes = {t: p / total for t, p in ajustado.items()}

    # 2) Top-p: mantém só o conjunto que acumula top_p, descartando a cauda
    ordenado = sorted(proporcoes.items(), key=lambda x: x[1], reverse=True)
    acumulado, mantidos = 0.0, {}
    for token, p in ordenado:
        mantidos[token] = p
        acumulado += p
        if acumulado >= top_p:
            break

    # 3) Sorteio dentro do conjunto mantido
    soma = sum(mantidos.values())
    sorteio = random.uniform(0, soma)
    acumulado = 0.0
    for token, p in mantidos.items():
        acumulado += p
        if sorteio <= acumulado:
            return token
    return ordenado[0][0]

print("Conservador (temp 0.1):", [amostrar(distribuicao, 0.1) for _ in range(6)])
print("Criativo   (temp 1.2):", [amostrar(distribuicao, 1.2) for _ in range(6)])
print("Top-p 0.5  (temp 1.2):", [amostrar(distribuicao, 1.2, 0.5) for _ in range(6)])
```

## 📤 Output Esperado

```
Conservador (temp 0.1): ['chegou', 'chegou', 'chegou', 'chegou', 'chegou', 'chegou']
Criativo   (temp 1.2): ['veio', 'chegou', 'atrasado', 'quebrado', 'veio', 'chegou']
Top-p 0.5  (temp 1.2): ['chegou', 'veio', 'chegou', 'chegou', 'veio', 'chegou']
```

Leia assim: temperatura baixa repetiu a palavra favorita; temperatura alta abriu o leque; top-p 0.5 cortou a cauda e impediu "era" de aparecer. É exatamente esse controle que você usa ao configurar um sistema.

## 🧪 Exercício Guiado

Para cada tarefa, escolha a configuração e justifique em uma frase:

1. Extrair dados de uma nota fiscal em JSON.
2. Escrever três variações de slogan para uma campanha.
3. Classificar 10.000 mensagens em categorias fixas.

Indique para cada uma: temperatura baixa ou alta, e zero-shot ou few-shot.

Dica: formato fixo pede previsibilidade; criatividade pede variação; classificação em escala costuma melhorar muito com exemplos.

## 🏆 Exercício Independente

Você precisa que um assistente responda dúvidas sobre o regulamento interno da empresa, que muda todo mês. Responda:

- RAG ou fine-tuning? Por quê?
- O que acontece com cada opção quando o regulamento muda?
- Como você evita que o modelo invente quando a resposta não está no documento?

Critério de sucesso: a escolha é RAG, a justificativa menciona atualização sem retreinar, e há uma regra explícita de "não encontrei" em vez de invenção.

## 🔄 Revisão Rápida

- **Lembre que** o modelo gera um token por vez, por probabilidade.
- **Use** temperatura baixa para código e JSON; alta para ideação.
- **Evite** mexer em temperatura e top-p ao mesmo tempo.
- **Prefira** few-shot quando a tarefa tem formato repetível.
- **Escolha** RAG para conhecimento que muda, fine-tuning para comportamento e estilo.
- **Sempre** trate o "não sei" como comportamento a construir.

### 🃏 Flashcards

- **P: O que significa autoregressivo?** R: Gerar um token por vez, usando os anteriores como contexto.
- **P: O que é top-p?** R: Um corte que mantém só os tokens mais prováveis até somar p.
- **P: Quando preferir fine-tuning a RAG?** R: Quando quer ensinar formato, estilo ou comportamento, não conhecimento atualizável.
- **P: O que é tool calling?** R: O modelo pedir a execução de uma função externa e receber o resultado.
- **P: Qual o risco de contexto longo?** R: O modelo presta menos atenção no meio do texto.

## ➡️ Próximo Passo

Com a base fechada, o próximo passo do roadmap é colocar a mão no código de verdade: Python para IA em nível de arquitetura, depois FastAPI, modelagem de dados e bancos. Essas aulas eu vou escrever no mesmo formato, e o mentor no chat fica disponível para qualquer dúvida — inclusive para revisar seus exercícios.

Quer o mergulho? O módulo original é `01-fundamentals/02-llm-fundamentals`, com as referências acadêmicas (Transformer, Chain-of-Thought, ReAct).
