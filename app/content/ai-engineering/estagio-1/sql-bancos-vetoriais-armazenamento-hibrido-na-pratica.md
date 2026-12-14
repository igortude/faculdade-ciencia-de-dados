## 🎯 Objetivo da Aula

Ao final desta aula você vai saber montar o armazenamento híbrido que sustenta um sistema de RAG: SQL guardando os fatos exatos e banco vetorial guardando o significado, com um filtro unindo os dois. É a última aula do Bloco 1 e a que transforma os conceitos da Fundação em arquitetura.

## 💡 Conceito Intuitivo

Volte ao consultório.

O **arquivo de pastas** (SQL) sabe responder "quais fichas são do paciente X", "quantas consultas em março", "quem tem plano premium". Precisão absoluta.

O **arquivo por semelhança** (vetorial) sabe responder "quais fichas falam de dor no joelho". Sentido, não valor exato.

Agora o caso real: "no plano premium, quais fichas falam de dor no joelho?". Nenhum dos dois sozinho resolve — o SQL filtra o plano, o vetorial ordena por semelhança. Juntos, respondem.

Isso é armazenamento híbrido: **filtrar primeiro, buscar por sentido depois**.

## 📚 Explicação Técnica

### Desmontando os termos

**SQL** é a linguagem de consulta do banco relacional: `SELECT`, `WHERE`, `JOIN`. Você usa para o que é exato e para metadados.

**Metadados** são os campos que acompanham cada pedaço de texto indexado: `source_id`, `titulo`, `data`, `curso`. Eles permitem filtrar antes da busca semântica.

**Filtro pré-busca** (`where`) é a chave do híbrido. Você restringe o universo ("só documentos deste aluno", "só este curso") e só então calcula semelhança. Sem filtro, um sistema com muitos documentos traz lixo relevante para outra pessoa — e às vezes para outro contexto.

**Chunking** é dividir o documento. Chunk grande traz contexto demais e dilui a semelhança; chunk pequeno demais perde o sentido. Um ponto de partida comum é 500–1000 caracteres com sobreposição de 50–100, e ajuste por teste.

**Reindexação idempotente** significa que ingerir o mesmo documento duas vezes substitui a versão antiga em vez de duplicar. Isso importa quando o conteúdo muda.

### O fluxo completo de RAG

1. Documento chega → limpar texto → dividir em chunks.
2. Cada chunk recebe metadados e um embedding.
3. Pergunta chega → embedding da pergunta.
4. Aplicar filtro (curso, dono, data) no banco vetorial.
5. Buscar os N chunks mais próximos.
6. Se nenhum passar do limite de relevância: responder "não encontrei".
7. Senão: enviar pergunta + chunks ao modelo, pedindo citação.

O passo 6 é o que separa sistema confiável de gerador de alucinação.

### 🧾 Glossário do módulo

- **SQL:** linguagem de consulta de banco relacional.
- **Metadado:** informação que descreve um chunk (título, origem, data).
- **Filtro pré-busca:** restringir o universo antes da semelhança.
- **Chunking:** dividir documento em pedaços indexáveis.
- **Sobreposição:** repetir parte do chunk anterior para não cortar sentido.
- **Reindexação idempotente:** reingerir substitui, não duplica.
- **Limite de relevância:** corte abaixo do qual a resposta é "não encontrei".

## 💻 Código Comentado

```python
import sqlite3

# 1) Banco relacional: fatos exatos.
con = sqlite3.connect(":memory:")
con.execute("CREATE TABLE aulas (id TEXT PRIMARY KEY, curso TEXT, titulo TEXT)")
con.executemany(
    "INSERT INTO aulas VALUES (?, ?, ?)",
    [
        ("a1", "ia", "Fundamentos de LLMs"),
        ("a2", "ds", "Regressão Linear"),
        ("a3", "ia", "Bancos vetoriais"),
    ],
)
con.commit()

# 2) "Banco vetorial" simplificado: id -> (metadados, vetor).
indice = {
    "a1": ({"curso": "ia"}, [0.9, 0.1]),
    "a2": ({"curso": "ds"}, [0.2, 0.8]),
    "a3": ({"curso": "ia"}, [0.8, 0.2]),
}

def similaridade(a, b):
    return sum(x * y for x, y in zip(a, b))  # simplificado para didática

def buscar(pergunta_vetor, curso):
    # 3) Filtro pré-busca: só olha o curso pedido. Híbrido começa aqui.
    candidatos = [(i, v) for i, (m, v) in indice.items() if m["curso"] == curso]

    # 4) Ordena por semelhança e corta em 2
    ranking = sorted(candidatos, key=lambda x: similaridade(x[1], pergunta_vetor), reverse=True)[:2]

    # 5) Junta com o SQL para trazer o título legível
    resultado = []
    for aula_id, score in ranking:
        titulo = con.execute("SELECT titulo FROM aulas WHERE id = ?", (aula_id,)).fetchone()[0]
        resultado.append({"titulo": titulo, "score": round(score, 3)})
    return resultado

print(buscar([0.85, 0.15], curso="ia"))
print(buscar([0.85, 0.15], curso="ds"))   # filtro muda o resultado
```

## 📤 Output Esperado

```
[{'titulo': 'Fundamentos de LLMs', 'score': 0.78}, {'titulo': 'Bancos vetoriais', 'score': 0.71}]
[{'titulo': 'Regressão Linear', 'score': 0.29}]
```

Na segunda consulta, o vetor é o mesmo, mas o filtro mudou o universo. Foi por isso que sobrou só a aula de DS — com score baixo, o que deveria disparar a regra de "não encontrei".

## 🧪 Exercício Guiado

Projete o esquema de uma coleção de documentos para um mentor de estudos, respondendo:

1. Quais metadados cada chunk precisa (mínimo 3)?
2. Qual filtro você aplicaria sempre, para não vazar conteúdo de outra pessoa?
3. Qual limite de relevância você usaria para dizer "não encontrei"?

Dica: o filtro de "dono" é obrigatório em qualquer sistema multiusuário.

## 🏆 Exercício Independente

Descreva, passo a passo, o que acontece quando o aluno envia o mesmo PDF duas vezes depois de editar uma página:

- o que muda no banco relacional;
- o que muda no índice vetorial;
- como você garante que a versão antiga não volte na busca.

Critério de sucesso: a resposta usa identificador estável de origem e reindexação que substitui (não duplica).

## 🔄 Revisão Rápida

- **Lembre que** SQL responde valor exato; vetorial responde sentido.
- **Use** filtro pré-busca antes da semelhança, sempre.
- **Evite** chunk gigante: dilui a busca e gasta contexto.
- **Pense** em metadados como o que permite filtrar sem olhar o texto.
- **Nunca** esqueça o "não encontrei" — é parte do produto.

### 🃏 Flashcards

- **P: O que é armazenamento híbrido?** R: SQL para fatos exatos e banco vetorial para significado, com filtro unindo os dois.
- **P: Por que filtrar antes de buscar por semelhança?** R: Para restringir o universo e evitar trazer conteúdo irrelevante ou de outra pessoa.
- **P: O que é reindexação idempotente?** R: Reingerir o mesmo documento substitui a versão antiga, sem duplicar.

## ➡️ Próximo Passo

O Bloco 1 está completo: profissão, LLM, Python, FastAPI, contratos e armazenamento. No Bloco 2 você entra em RAG de verdade — busca híbrida, reranking e chunking semântico. O mentor no chat fica à disposição para revisar seus exercícios e tirar dúvidas.

Quer o mergulho? `01-fundamentals/06-databases`.
