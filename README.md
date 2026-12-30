# FastAPI API 

![Work in progress](https://img.shields.io/badge/status-Work_In_Progress-orange)

[![Português](https://img.shields.io/badge/idioma-Portugu%C3%AAs-green)](#)
[![English](https://img.shields.io/badge/language-English-blue)](README.en.md)

API REST construída com **FastAPI**, **Python 3.12**, **Gunicorn/Uvicorn** e **SQLite** (via SQLAlchemy assíncrono), containerizada com Docker.

## Stack

- **Python** 3.12 (`python:3.12-slim`)
- **FastAPI** + **Gunicorn** (2 workers `uvicorn.workers.UvicornWorker`)
- **Pydantic Settings** para configuração via variáveis de ambiente
- **SQLite** (inicialização via `criar_tabelas.py`)
- **Docker** (usuário não-root `appuser` e `entrypoint.sh`)

## Estrutura esperada

```text
.
├── core/
│   └── configs.py
├── criar_tabelas.py
├── main.py
├── requirements.txt
├── entrypoint.sh
├── Dockerfile
├── .dockerignore
└── .env              # não versionado e ignorado no build Docker
```

## Configuração (`.env`)

A aplicação exige as variáveis abaixo (validadas pelo Pydantic Settings na inicialização). Crie um arquivo `.env` na raiz do projeto (sem versionar no Git):

```env
DB_URL=sqlite+aiosqlite:///./app.db
JWT_SECRET=troque-por-um-segredo-forte
```

> **Atenção:** o `.env` deve estar no `.gitignore` e no `.dockerignore` para não embutir segredos nas camadas da imagem.

## Executando com Docker

### 1. Build da imagem

```powershell
docker build -t fastapi:dev .
```

### 2. Subir o container (recomendado — em background)

```powershell
docker run -d --name fastapi-local -p 8000:8000 --env-file .env fastapi:dev
```

*(O `entrypoint.sh` executa `python criar_tabelas.py` automaticamente antes de subir o Gunicorn.)*

Se preferir rodar sem `.env`, passe as variáveis diretamente:

```powershell
docker run -d --name fastapi-local -p 8000:8000 `
  -e DB_URL="sqlite+aiosqlite:///./app.db" `
  -e JWT_SECRET="troque-por-um-segredo-forte" `
  fastapi:dev
```

### 3. Validar se a API está no ar

- **Docs (Swagger):** `http://localhost:8000/docs`
- **Status do container:** `docker container ls`
- **Logs em tempo real:** `docker logs -f fastapi-local`

## Comandos úteis do dia a dia

| Ação | Comando |
| --- | --- |
| Ver containers em execução | `docker container ls` |
| Ver todos os containers (inclusive parados) | `docker container ls -a` |
| Ver logs | `docker logs fastapi-local` |
| Abrir shell dentro do container | `docker exec -it fastapi-local /bin/sh` |
| Rodar `criar_tabelas.py` manualmente | `docker exec -it fastapi-local python criar_tabelas.py` |
| Parar o container | `docker stop fastapi-local` |
| Remover o container (antes de recriar com o mesmo nome) | `docker rm -f fastapi-local` |
| Testar em foreground removendo ao sair | `docker run --rm -p 8000:8000 --env-file .env fastapi:dev` |

## Observações importantes

- **Quebra de linha no `entrypoint.sh`:** salve sempre com **LF (`\n`)**. No Windows, CRLF (`\r\n`) pode impedir o script de executar dentro do Linux.
- **Reset de banco no boot:** se o `criar_tabelas.py` contiver `drop_all`, toda recriação do container apagará e recriará as tabelas. Antes de usar volumes ou migrar para produção, remova o `drop_all` incondicional (deixando apenas `create_all` ou controlando via variável de ambiente).
- **Persistência:** atualmente o SQLite vive no filesystem efêmero do container. Para persistência real entre recriações, o próximo passo recomendado é remover o `drop_all` e configurar um volume nomeado ou migrar para PostgreSQL via `docker-compose.yml`.
