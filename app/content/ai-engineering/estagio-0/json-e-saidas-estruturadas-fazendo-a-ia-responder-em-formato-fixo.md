## 🎯 Objetivo da Aula

Ao final desta aula você vai saber por que "responder em JSON" é a diferença entre um brinquedo e um sistema, o que é um contrato de saída e o que fazer quando o modelo devolve algo quebrado. É a aula que transforma texto bonito em dado que um programa consegue usar.

## 💡 Conceito Intuitivo

Imagine que você pede a um estagiário: "me diga os dados do cliente".

Ele pode responder: "O João, que mora ali na rua tal, tem uns 30 e poucos anos, e o telefone é aquele."

Bonito, humano, inútil para um sistema. O computador não sabe onde termina o nome e começa a idade.

Agora peça: "preencha esta ficha". Nome em um campo, idade em outro, telefone em outro. Se ele não souber a idade, escreve "não informado" em vez de inventar "uns 30 e poucos".

JSON é a ficha. **Saída estruturada** é a regra de que a IA preenche a ficha, não conversa solto.

## 📚 Explicação Técnica

### Desmontando os termos

**JSON** é um formato de texto com pares de chave e valor:

```json
{"nome": "João", "idade": 34, "telefone": null}
```

Chaves entre aspas, valores podem ser texto, número, booleano (`true`/`false`), lista (`[]`), objeto (`{}`) ou `null` (vazio).

**Contrato de saída** é a combinação: quais chaves existem, de que tipo, quais são obrigatórias. Se o contrato diz `idade: número`, o programa pode somar. Se vier texto, quebra.

**Validação** é conferir se a resposta respeita o contrato antes de usar. Sem validação, um campo faltando derruba a aplicação inteira três camadas depois, onde é difícil achar a causa.

Três padrões que você vai encontrar:

1. **JSON mode**: você pede "responda só em JSON" no prompt. Funciona, mas não garante nada.
2. **JSON Schema / structured output**: você declara o formato e o provedor força o modelo a obedecer. É o mais confiável.
3. **Validação no seu código**: sempre. Mesmo com structured output, confira antes de usar.

**Por que o modelo erra o JSON?** Porque ele completa texto, e texto livre é mais provável do que JSON perfeito. Ele pode esquecer uma chave, colocar vírgula sobrando ou escrever "Aqui está o JSON:" antes do bloco — e aí o programa não consegue ler.

### 🧾 Glossário do módulo

- **JSON:** formato de texto com chaves e valores.
- **Schema:** descrição do formato esperado (quais campos, quais tipos).
- **Structured output:** recurso que força o modelo a responder no schema.
- **Validação:** conferência de que a resposta respeita o contrato.
- **Parse:** transformar texto em estrutura que o programa entende.
- **Fallback:** plano B quando a resposta vem inválida.

## 💻 Código Comentado

```python
import json

# Resposta "quase" certa de um modelo: veio com texto em volta do JSON.
resposta_bruta = 'Aqui está: {"nome": "João", "idade": 34, "plano": "premium"}'

def extrair_json(texto: str) -> dict | None:
    """Tenta ler o JSON mesmo quando o modelo enfeita a resposta."""
    try:
        return json.loads(texto)                 # caso ideal: só o JSON
    except json.JSONDecodeError:
        inicio, fim = texto.find("{"), texto.rfind("}")
        if inicio == -1 or fim == -1:
            return None
        try:
            return json.loads(texto[inicio:fim + 1])  # recorta o bloco
        except json.JSONDecodeError:
            return None                          # fallback: não deu

dados = extrair_json(resposta_bruta)
if dados is None:
    print("Resposta inválida: pedir de novo ou usar fallback")
else:
    # Validação do contrato antes de usar
    obrigatorios = {"nome": str, "idade": int}
    faltando = [k for k, t in obrigatorios.items() if not isinstance(dados.get(k), t)]

    if faltando:
        print("Contrato quebrado nos campos:", faltando)
    else:
        print(f"{dados['nome']} tem {dados['idade']} anos no plano {dados.get('plano', 'free')}")
```

## 📤 Output Esperado

```
João tem 34 anos no plano premium
```

Troque `resposta_bruta` por `'Não sei responder isso.'` e o programa imprime `Resposta inválida: pedir de novo ou usar fallback` — em vez de quebrar. Essa é a diferença entre um sistema e uma demo.

## 🧪 Exercício Guiado

Escreva o JSON que você pediria à IA para preencher, com estas regras:

1. Um contato com `nome` (texto), `email` (texto ou null) e `aceita_contato` (booleano).
2. Uma regra: se o e-mail não for conhecido, o campo deve ser `null`, nunca inventado.
3. Diga quais campos são obrigatórios.

Dica: obrigatório é o que o sistema não consegue viver sem.

## 🏆 Exercício Independente

Imagine que a IA deve classificar mensagens de clientes em três categorias: `duvida`, `reclamacao` ou `elogio`. Escreva:

- o schema JSON de saída (campos e tipos);
- uma regra para o caso de mensagem ambígua;
- o que seu código deve fazer se o modelo devolver `"categoria": "outro"`.

Critério de sucesso: existe uma categoria de fallback declarada e uma ação definida para resposta fora do contrato.

## 🔄 Revisão Rápida

- **Lembre que** JSON é ficha, não conversa.
- **Use** schema para declarar o formato e validação para conferir.
- **Evite** confiar só no pedido "responda em JSON" no prompt.
- **Pense** no fallback antes de escrever o caminho feliz.
- **Nunca** deixe o modelo inventar um dado que o sistema usa para decidir dinheiro.

### 🃏 Flashcards

- **P: O que é saída estruturada?** R: Fazer o modelo responder num formato fixo, definido por um schema.
- **P: Por que validar mesmo com structured output?** R: Porque falhas acontecem; validar evita que o erro se espalhe pelo sistema.
- **P: O que fazer quando o JSON vem inválido?** R: Recortar o bloco e tentar de novo, ou acionar um fallback definido.

## ➡️ Próximo Passo

Agora você tem dado estruturado. O próximo problema é onde guardá-lo — e onde guardar o *significado* das coisas, que é o que a IA precisa para lembrar. Na próxima aula: bancos de dados e bancos vetoriais, sem matemática.

O roadmap original cobre modelagem e contratos em `01-fundamentals/05-data-modeling`.
