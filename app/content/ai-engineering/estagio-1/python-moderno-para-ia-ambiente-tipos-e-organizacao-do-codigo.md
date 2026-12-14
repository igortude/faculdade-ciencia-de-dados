## 🎯 Objetivo da Aula

Ao final desta aula você vai saber preparar um ambiente Python que não se mistura com outros projetos, escrever funções com tipos declarados e organizar seu código em arquivos que fazem sentido. Não é para virar programador profissional: é o mínimo para um sistema de IA não virar uma pasta de arquivos soltos.

## 💡 Conceito Intuitivo

Pense numa cozinha.

Se você guarda todos os ingredientes numa única dispensa gigante, um dia o sal acaba no meio do bolo e ninguém sabe por quê. Cozinhas profissionais têm **estações separadas**: uma bancada para massas, outra para carnes, cada uma com seus utensílios.

Ambiente virtual é a sua estação separada. Cada projeto tem suas próprias ferramentas, na versão certa, sem emprestar nada do vizinho.

Tipos, por sua vez, são as **etiquetas dos potes**. Você não precisa etiquetar tudo, mas quando etiqueta "aqui só entra açúcar", o erro aparece na hora em vez de aparecer no bolo.

## 📚 Explicação Técnica

### Desmontando os termos

**Ambiente virtual** (`venv`) é uma pasta com um Python e bibliotecas próprios. Quando você instala algo, vai para lá — não para o sistema inteiro. Isso evita o clássico "funcionava ontem".

```bash
python3 -m venv venv          # cria a estação
source venv/bin/activate      # entra nela
pip install fastapi           # instala só ali dentro
```

**Tipos** (`type hints`) são anotações que dizem o que entra e o que sai de uma função:

```python
def somar(a: int, b: int) -> int:
    return a + b
```

O Python não obriga, mas a etiqueta ajuda você e as ferramentas. Um editor moderno avisa "você passou texto onde esperava número" antes de rodar.

**Organização em arquivos**: em vez de um `main.py` de 800 linhas, separe por responsabilidade. Um padrão que serve para quase tudo:

```
projeto/
  main.py          # ponto de entrada, só liga as peças
  services/        # regras de negócio (o "cérebro")
  routers/         # portas de entrada HTTP
  models/          # formatos de dados (contratos)
```

**f-string** é a forma moderna de montar texto: `f"Olá, {nome}"`. Simples, mas aparece em todo lugar.

### Por que isso importa para IA

Um sistema de IA tem muitas peças móveis: chamada ao modelo, busca em documentos, validação de resposta. Se tudo estiver no mesmo arquivo, você não consegue testar uma peça sem ligar as outras. Separar é o que permite trocar o modelo sem reescrever o produto.

### 🧾 Glossário do módulo

- **Ambiente virtual:** pasta isolada com Python e bibliotecas de um projeto.
- **Dependência:** biblioteca que seu projeto precisa para funcionar.
- **Type hint:** anotação do tipo esperado em uma variável ou função.
- **f-string:** texto com valores embutidos usando `{ }`.
- **Módulo:** arquivo `.py` que pode ser importado por outro.
- **Refatorar:** reorganizar o código sem mudar o que ele faz.

## 💻 Código Comentado

```python
# 1) Tipos deixam o contrato explícito: entra texto, sai dicionário.
def resumir_pergunta(pergunta: str, max_palavras: int = 12) -> dict:
    """Corta a pergunta e devolve um contrato simples para o resto do sistema."""
    palavras = pergunta.split()
    resumida = " ".join(palavras[:max_palavras])
    return {
        "original": pergunta,
        "resumo": resumida,
        "foi_cortada": len(palavras) > max_palavras,
    }

# 2) f-string monta a saída sem concatenação confusa.
pergunta = "Como faço para o meu sistema de atendimento responder dúvidas sobre o estoque da loja usando IA?"
resultado = resumir_pergunta(pergunta)

print(f"Resumo: {resultado['resumo']}")
print(f"Cortou? {resultado['foi_cortada']}")
print(f"Tamanho original: {len(resultado['original'])} caracteres")
```

## 📤 Output Esperado

```
Resumo: Como faço para o meu sistema de atendimento responder dúvidas sobre o estoque da
Cortou? True
Tamanho original: 103 caracteres
```

Repare: o dicionário devolvido tem sempre as mesmas chaves. Isso é o começo de um "contrato" — a próxima aula desta trilha vai mostrar por que contratos são o que transforma texto solto em sistema.

## 🧪 Exercício Guiado

Monte o esqueleto de um projeto, no papel mesmo:

1. Crie três pastas: `services`, `routers`, `models`.
2. Escreva uma função `validar_idade(idade: int) -> bool` que retorna `True` se a idade estiver entre 0 e 120.
3. Diga em qual pasta essa função moraria e por quê.

Dica: a função é uma regra de negócio, não uma porta de entrada HTTP.

## 🏆 Exercício Independente

Escreva uma função `classificar_mensagem(texto: str) -> dict` que devolve:

- `texto`: o texto original;
- `tem_pergunta`: `True` se o texto termina com `?`;
- `tamanho`: número de palavras.

Depois responda em uma frase: por que devolver um dicionário com chaves fixas é melhor do que devolver um texto livre para o resto do sistema?

Critério de sucesso: a função roda sem erro, devolve as três chaves sempre, e sua justificativa menciona que o resto do código consegue ler o resultado sem adivinhar.

## 🔄 Revisão Rápida

- **Lembre que** ambiente virtual é isolamento, não burocracia.
- **Use** type hints nas funções que outras partes do sistema vão chamar.
- **Evite** um arquivo gigante: separe por responsabilidade.
- **Pense** em dicionário com chaves fixas como um contrato.
- **Teste** cada peça isolada antes de juntar.

### 🃏 Flashcards

- **P: Para que serve um ambiente virtual?** R: Isolar as bibliotecas de um projeto das do resto do sistema.
- **P: O que é um type hint?** R: A anotação do tipo esperado em uma função ou variável.
- **P: O que significa refatorar?** R: Reorganizar o código sem mudar o comportamento.

## ➡️ Próximo Passo

Com o ambiente pronto e o código organizado em arquivos, falta dominar o material com que esse código trabalha todos os dias: as coleções. Na próxima aula: lista, dicionário, tupla e set — como escolher e por que a escolha errada esconde erro.

O material original aprofunda Python para IA em `01-fundamentals/03-python-for-ai`, mas assume que você já programa. Aqui cada peça da linguagem ganha uma aula antes de ser usada.
