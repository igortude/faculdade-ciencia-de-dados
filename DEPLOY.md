# Deploy — ADSU (AI & Data Skills University)

Como este app roda hoje (Linux, systemd de usuário).

## Requisitos

- **Python 3.11** (obrigatório: `chromadb==0.5.3` não funciona no 3.14)
- **Ollama** rodando em `http://localhost:11434` com um modelo de chat instalado

## Instalação

```bash
cd ~/Documentos/GIT/Cientista_Dados
python3.11 -m venv venv
./venv/bin/pip install -r requirements.txt
cp .env.example .env    # preencher chaves se for usar Arena.ai/Tavily
```

## Subir manualmente

```bash
./venv/bin/uvicorn main:app --host 127.0.0.1 --port 8000
```

Abrir: <http://127.0.0.1:8000>

## Rodar como serviço (systemd de usuário)

O unit está em `~/.config/systemd/user/adsu.service`.

```bash
systemctl --user daemon-reload
systemctl --user enable --now adsu.service
systemctl --user status adsu.service
journalctl --user -u adsu.service -f
```

`loginctl enable-linger $USER` já está ativo, então o serviço sobe no boot e
continua rodando sem sessão aberta.

## Atalho no menu de aplicativos

O app aparece no menu do sistema por um arquivo **fora do repositório**:

```
~/.local/share/applications/adsu.desktop   →   Name=ADSU — AI & Data Skills University
~/.local/bin/adsu-open.sh                  →   sobe o serviço e abre a janela
~/.local/bin/adsu-window                   →   janela própria (WebKitGTK)
```

Consequência prática: mudar nome/descrição no repositório **não** altera o
menu. O rótulo exibido pelo GNOME vem só do `Name=` desse `.desktop`. Depois de
editar, atualizar o banco de atalhos:

```bash
update-desktop-database ~/.local/share/applications
```

A janela aberta pelo atalho usa o `<title>` de `app/static/index.html`; é por
isso que existem dois lugares para o mesmo nome.

### Ícone na dock

O atalho não abre uma aba do navegador: ele chama `adsu-window`, uma janela
WebKitGTK que se identifica como o aplicativo `adsu` (`app_id`/`WM_CLASS`). É
essa identidade que faz a dock casar a janela com `adsu.desktop` e mostrar o
ícone da ADSU — uma aba comum herdaria o ícone do navegador.

- `StartupWMClass=adsu` no `.desktop` precisa casar com o `app_id` da janela.
- O atalho sobe a janela como unidade systemd de usuário (`adsu-window.service`),
  então ela não morre junto com o processo que a abriu; abrir de novo só foca a
  janela existente.
- O ícone é procurado como `adsu` no tema `hicolor`; se o diretório do usuário
  não tiver `index.theme`, o ícone não é encontrado (há cópia em
  `~/.local/share/pixmaps/adsu.png` como alternativa).
- Sem WebKitGTK instalado, `adsu-open.sh` cai de volta para `xdg-open`.
- Opcional: para a janela abrir maximizada no Umbriel, adicionar em
  `~/.config/umbriel/config.toml`:

```toml
[[window_rule]]
match.app_id = "^adsu$"
default_maximize = true
```


## Verificação

```bash
curl -s http://127.0.0.1:8000/health | python3 -m json.tool
```

Esperado: `"status": "ok"` com `chromadb: ok` e `sqlite: ok`.

## Segurança — leia antes de expor

- O serviço escuta **apenas em 127.0.0.1** por padrão. Não troque para `0.0.0.0`
  sem colocar autenticação na frente.
- O app **não tem login**. Qualquer pessoa com acesso à URL usa o mentor e o
  `/api/code/execute`.
- O sandbox de `app/services/code_runner.py` bloqueia só algumas palavras —
  é adequado para uso local, **não** para rede pública.
- `.env` (chaves de API) não é versionado. Nunca comitar.

## Acesso remoto recomendado

Em vez de abrir porta na internet, usar Tailscale (rede privada) ou túnel SSH:

```bash
ssh -L 8000:127.0.0.1:8000 usuario@maquina
```

## Escolha de modelo do mentor

O seletor em **Console do Mentor IA → Modelo** é montado dinamicamente por
`GET /api/models` e agrupado em três blocos:

| Grupo | Exemplos | Custo |
|---|---|---|
| ⭐ Routers Arena | `coding-router-preview`, `claude-coding-router-preview` | pago por token (baixo) |
| Arena.ai — modelos | `claude-sonnet-5-5`, `gpt-6.2-sol`, `gemini-4-neon`… | pago por token |
| Ollama — local | `qwen2.5-coder:3b`, `llama3.2:1b`… | grátis |

Os dois routers **escolhem sozinhos** o modelo upstream mais adequado — é a
opção recomendada para estudar: boa qualidade sem você precisar decidir entre
dezenas de modelos. A escolha fica salva em `localStorage` no navegador.

A decisão "Arena ou Ollama" é explícita em `app/services/model_catalog.py`
(catálogo + prefixo `arena:`), não mais por adivinhação do nome.
Se `ARENA_API_KEY` estiver vazia, o app ignora modelos remotos e usa o Ollama.

## Ollama como serviço

O mentor local depende do Ollama. Ele roda como serviço de **usuário**:

```bash
systemctl --user enable --now ollama.service
systemctl --user status ollama.service
```

O `adsu.service` declara `Wants=ollama.service`, então sobe junto.

> Existe também `/etc/systemd/system/ollama.service` (sistema, **desabilitado**).
> Não habilite os dois — brigam pela porta 11434. O de usuário foi escolhido
> porque não exige sudo e o linger já está ativo.

## Se o Ollama cair

O app degrada em vez de quebrar:

- `/api/chat` com modelo local → mensagem amigável no stream
- endpoints que geram texto (dicas, lições) → **HTTP 503** com instrução
- modelos da **Arena continuam funcionando** (útil como plano B)
