# Acervo — como o aluno ensina o modelo com o próprio material

O Acervo é a biblioteca pessoal do aluno. PDF, página web ou trecho colado entram
no ChromaDB, e o mentor consulta esse material **antes de responder** — citando o
título da fonte.

> **Isso não treina o modelo.** Fine-tuning seria caro, lento e esqueceria
> detalhes. O que o Acervo faz é *retrieval*: o modelo continua o mesmo, mas passa
> a ter acesso ao material certo na hora certa.

## Por que assim

Mesmo princípio do iTude/ITA, adaptado ao que a ADSU já usa:

```
fonte (PDF / URL / nota)
   → extração de texto
   → limpeza
   → chunks de ~1.200 caracteres com sobreposição de 150
   → ChromaDB (coleção "acervo")
   → busca semântica injetada no prompt
```

Vantagens sobre treinar:

- entra em segundos, não em horas;
- o aluno vê exatamente o que o modelo consultou;
- remover uma fonte é um clique — no fine-tuning, seria um retreino;
- funciona com modelos pequenos (3B–8B), que não teriam capacidade de absorver
  um curso inteiro por fine-tuning local.

## Como usar

Na aba **Acervo**:

1. **URL** — cole o endereço de uma página pública ou de um PDF.
2. **Arquivo** — envie PDF, TXT, MD, CSV, DOCX, ODT ou RTF (até 20 MB).
3. **Colar trecho** — para sites que bloqueiam coleta automática. Dê um título e
   cole o texto.
4. **Testar consulta** — mostra exatamente o que o mentor encontraria.

Depois disso, basta perguntar no **Mentor IA**. Quando há material relevante, ele
recebe um bloco `<acervo_do_aluno>` no prompt e é instruído a citar o título.

A geração de aulas também usa o Acervo: se o tópico da aula tem material
relacionado, ele vira a fonte principal da aula.

## Formatos e limites

| Item | Limite |
|---|---|
| Upload | 20 MB por arquivo |
| Download de URL | 5 MB por página |
| Texto por fonte | 600.000 caracteres (~500 trechos) |
| Trechos por fonte | 500 |
| Busca | 2–6 resultados, distância máxima 1,35 |

Extração:

| Formato | Ferramenta |
|---|---|
| PDF com texto | `pdftotext` (poppler-utils), fallback `pypdf` |
| DOCX / ODT / RTF | `pandoc` |
| HTML / TXT / MD / CSV | stdlib |

PDF digitalizado (imagem) não tem texto extraível — precisa de OCR antes.

## API

| Método | Rota | Função |
|---|---|---|
| `POST` | `/api/acervo/url` | `{"url": "...", "title": "opcional"}` |
| `POST` | `/api/acervo/arquivo` | corpo binário + header `X-Filename` |
| `POST` | `/api/acervo/nota` | `{"title": "...", "text": "..."}` |
| `GET` | `/api/acervo` | fontes + estatísticas |
| `GET` | `/api/acervo/busca?q=...&n=5` | busca semântica |
| `DELETE` | `/api/acervo/{source_id}` | remove a fonte inteira |

O upload usa corpo bruto (não multipart) para não depender de `python-multipart`.

## Segurança

- Só `http` e `https`.
- Resolução DNS validada em cada salto de redirecionamento: loopback, privado,
  link-local, reservado e multicast são recusados (proteção contra SSRF).
- Limite de bytes durante o download, não depois.
- Nenhum conteúdo do Acervo é versionado: `data/` está no `.gitignore`.

## Quando o site bloqueia

`HTTP 403` ou `429` significam bloqueio de coleta, não erro da ADSU. Use
**Colar trecho**: selecione o texto no navegador, cole com um título, e o mentor
consulta do mesmo jeito.

## Remover uma fonte

Na lista de fontes, clique no `✕`. O material sai do índice na hora; aulas já
geradas não mudam.

## Reindexar

Adicionar a mesma origem de novo substitui a versão anterior — não duplica.
