# Deploy — ADSU (Faculdade de Ciência de Dados)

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
