## 🎯 Objetivo da Aula

Ao final desta aula você vai ler e escrever arquivos com `pathlib` sem estragar acentos, converter dados para JSON e de volta, e chamar uma API HTTP com timeout, cabeçalho de autenticação e tratamento de status. Vai também saber guardar a resposta em disco para não pagar duas vezes pela mesma chamada.

Isso importa porque é exatamente o que um sistema de IA faz o dia inteiro: lê documento, monta JSON, manda para o modelo por HTTP, salva o resultado.

## 💡 Conceito Intuitivo

Três objetos do mundo real:

- **Arquivo** é o caderno: você abre, lê ou escreve, e fecha. Se esquece de fechar, a página fica presa.
- **JSON** é o envelope: um formato de texto que qualquer linguagem entende, com regras fixas de abrir e fechar.
- **HTTP** é o carteiro: você entrega um pedido em um endereço, ele leva, espera a resposta e volta. Se o destinatário não atende, o carteiro não espera para sempre — tem prazo (timeout).

## 📚 Explicação Técnica

### Arquivos com `pathlib`

```python
from pathlib import Path

caminho = Path("dados") / "resposta.json"   # monta o caminho sem "/" na mão
texto = caminho.read_text(encoding="utf-8") # lê inteiro de uma vez
caminho.write_text('{"ok": true}', encoding="utf-8")  # escreve (cria ou sobrescreve)
caminho.exists()
caminho.parent.mkdir(parents=True, exist_ok=True)     # cria a pasta se faltar
```

`encoding="utf-8"` não é opcional no Brasil: sem ele, acento vira caractere quebrado em outra máquina.

Para arquivos grandes, leia linha a linha:

```python
with caminho.open(encoding="utf-8") as arquivo:
    for linha in arquivo:
        processar(linha.rstrip("\n"))
```

O `with` fecha o arquivo mesmo se der erro no meio — é o "fechar a página" garantido.

### JSON: texto com regras

```python
import json

dados = {"texto": "olá", "tags": ["a", "b"], "ok": True}
texto = json.dumps(dados, ensure_ascii=False, indent=2)
volta = json.loads(texto)

print(volta["tags"][0])   # 'a'
```

- `dumps` = dicionário → texto. `loads` = texto → dicionário.
- `ensure_ascii=False` mantém acentos legíveis em vez de `\u00e9`.
- `indent=2` formata para leitura humana (não use em tráfego: aumenta bytes).
- `loads` só aceita **JSON puro**: texto em volta quebra, como você viu na aula de erros.

### HTTP com `httpx`

```python
import httpx

resposta = httpx.get(
    "https://api.exemplo.com/modelos",
    headers={"Authorization": "Bearer SUA_CHAVE"},
    timeout=10.0,               # sempre. Sem isso, o programa pode travar minutos
)
resposta.raise_for_status()     # transforma 4xx/5xx em exceção
dados = resposta.json()
```

O `status_code` conta a história:

| Código | Significado | O que fazer |
|---|---|---|
| 200 | ok | ler a resposta |
| 400 | pedido inválido | corrigir o que você mandou |
| 401 | sem autorização | conferir a chave |
| 404 | não existe | conferir a URL |
| 429 | pedidos demais | esperar e tentar de novo |
| 500 | erro do servidor | tentar de novo mais tarde |

`timeout=10.0` é a linha mais importante do exemplo. Sem ele, seu script fica parado esperando para sempre quando a rede engasga.

### POST com corpo JSON

```python
resposta = httpx.post(
    "https://api.exemplo.com/chat",
    json={"mensagem": "olá"},   # já serializa e põe Content-Type: application/json
    headers={"Authorization": f"Bearer {chave}"},
    timeout=30.0,
)
```

Use `json=` (não `data=`): ele faz o `json.dumps` e o cabeçalho certo por você.

### Cache em disco: não pague duas vezes

```python
def com_cache(chave: str, gerar):
    caminho = Path("cache") / f"{chave}.json"
    if caminho.exists():
        return json.loads(caminho.read_text(encoding="utf-8"))
    valor = gerar()
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(valor, ensure_ascii=False), encoding="utf-8")
    return valor
```

É o mesmo princípio do cache de áudio da ADSU: hash do pedido vira nome de arquivo; se existe, usa; se não, gera e guarda.

### Segredos nunca no código

```python
import os
chave = os.environ["MINHA_CHAVE"]   # vem do ambiente, não do arquivo versionado
```

Se a chave está no código, está no Git, está no histórico, está vazada.

### 🧾 Glossário do módulo

- **`pathlib`:** forma moderna de trabalhar com caminhos.
- **`with`:** garante fechar o recurso ao sair do bloco.
- **JSON:** formato de texto para dados estruturados.
- **Serializar:** transformar objeto em texto (`dumps`).
- **Desserializar:** texto em objeto (`loads`).
- **HTTP:** protocolo de pedido/resposta usado por APIs.
- **Status code:** número que resume o resultado (200, 404...).
- **Timeout:** prazo máximo de espera.
- **Cache:** guardar resultado para reutilizar.

## 💻 Código Comentado

Um cliente mínimo que chama uma API, valida e guarda em disco:

```python
import json
import os
from pathlib import Path

import httpx

CACHE = Path("cache") / "modelos.json"

def baixar_modelos() -> list[dict]:
    chave = os.environ.get("API_KEY")
    if not chave:
        # Falha cedo: sem chave, não adianta tentar a rede.
        raise ValueError("defina API_KEY no ambiente")

    resposta = httpx.get(
        "https://api.exemplo.com/v1/modelos",
        headers={"Authorization": f"Bearer {chave}"},
        timeout=10.0,
    )
    resposta.raise_for_status()          # 401/404/500 viram exceção aqui
    dados = resposta.json()
    return dados["data"]                 # o campo que interessa

def modelos_com_cache() -> list[dict]:
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    modelos = baixar_modelos()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(modelos, ensure_ascii=False, indent=2), encoding="utf-8")
    return modelos

if __name__ == "__main__":
    for modelo in modelos_com_cache():
        print(modelo.get("id"))
```

## 📤 Output Esperado

```text
modelo-pequeno
modelo-grande
```

Na primeira execução, o script chama a API; na segunda, sai do cache e funciona até sem internet (enquanto o arquivo existir). Se a chave faltar, ele para na hora com `ValueError`, sem tentar a rede.

## 🧪 Exercício Guiado

1. Crie `dados/entrada.json` com `{"nome": "Ana", "idade": 25}` e leia de volta com `pathlib`.
2. Escreva `salvar_json(caminho, dados)` que grava com `indent=2` e `ensure_ascii=False`.
3. Chame `httpx.get("https://httpbin.org/status/404", timeout=5)` e veja a exceção de `raise_for_status`.
4. Explique, em uma frase, por que `timeout` é obrigatório.

## 🏆 Exercício Independente

Escreva `buscar(url)` com:

- timeout de 10 s;
- `raise_for_status()`;
- cache em `cache/<hash-da-url>.json` (use `hashlib.sha256`);
- retorno do JSON.

Depois chame duas vezes a mesma URL (pode usar `https://httpbin.org/json`) e prove que a segunda não foi à rede.

Critério de sucesso: a segunda chamada funciona **sem internet** (desligue o Wi-Fi para testar), e o arquivo de cache aparece na pasta com o JSON legível.

## 🔄 Revisão Rápida

- **Sempre** `encoding="utf-8"`.
- **Sempre** `timeout` em chamada HTTP.
- **Use** `json=` no POST, não `data=`.
- **Chame** `raise_for_status()` antes de ler a resposta.
- **Guarde** segredo em variável de ambiente, nunca no código.

### 🃏 Flashcards

- **P: O que `json.dumps` faz?** R: Transforma objeto em texto JSON.
- **P: Por que `timeout` é obrigatório?** R: Sem ele, uma rede lenta trava o programa.
- **P: O que 401 significa?** R: Sem autorização — chave ausente ou inválida.
- **P: Como não pagar duas vezes pela mesma chamada?** R: Guardando a resposta em cache por chave.

## ➡️ Próximo Passo

Você já conversa com o mundo. Na próxima aula: dar forma aos dados com classes e dataclasses — para que o dicionário "solto" vire um contrato com nome e validação.
