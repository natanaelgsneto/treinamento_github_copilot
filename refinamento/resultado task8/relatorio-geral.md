# Task 8 - Containerizacao

**Data:** 2026-12-14
**Status:** implementada, executada e validada
**Especificacao:** [task_8.md](../tasks/task_8.md)

## Resumo

A Task 8 preparou o ambiente Docker reproduzivel para a API e o MongoDB.

As principais entregas foram:

- Dockerfile multi-stage enxuto em [Dockerfile](../../ms-cadastro-funcionario/Dockerfile);
- `.dockerignore` em [.dockerignore](../../ms-cadastro-funcionario/.dockerignore);
- Compose com API, MongoDB, rede e volume persistente em [docker-compose.yml](../../ms-cadastro-funcionario/docker-compose.yml);
- configuracoes Docker adicionadas ao [.env.example](../../ms-cadastro-funcionario/.env.example);
- usuario nao privilegiado no runtime;
- host e porta configuraveis no Uvicorn;
- health check da imagem e health check do MongoDB;
- dependencia da API em `service_healthy`;
- comandos Docker atualizados no [README.md](../../ms-cadastro-funcionario/README.md).

## Dockerfile

O Dockerfile possui duas etapas:

1. `builder`: gera wheels das dependencias declaradas em `requirements/base.txt`;
2. `runtime`: instala somente as wheels necessarias, copia o codigo da aplicacao e executa como `appuser`.

O conteiner nao precisa de compiladores em runtime. O comando Uvicorn usa `API_HOST` e `API_PORT`, com valores seguros como fallback.

## Docker Compose

O Compose define:

- rede interna `funcionarios`;
- volume nomeado `mongodb_data`;
- MongoDB na porta interna 27017;
- configuracao MongoDB sem credenciais fixas;
- health check MongoDB com `db.adminCommand('ping')`;
- inicializacao da API somente apos o MongoDB ficar saudavel;
- reinicio automatico dos dois servicos.

Nao foram publicados no Compose usuarios ou senhas MongoDB reais. `.env.example` contem apenas parametros de exemplo.

## Configuracao por ambiente

Os principais parametros configuraveis sao:

- `API_HOST`;
- `API_PORT`;
- `DATABASE_NAME`;
- `ENVIRONMENT`;
- `LOG_LEVEL`;
- `CORS_ALLOWED_ORIGINS`;
- `MONGODB_URL`.

O settings Pydantic aceita `CORS_ALLOWED_ORIGINS` como uma lista separada por virgulas, alem do formato normal de lista.

## Validacao executada

- `docker compose config`: **passou**;
- `git diff --check`: **passou**;
- suite unitaria: **187 testes passaram**;
- factory FastAPI e rota `/health`: **passou**;
- `docker compose config`: **passou**;
- build da imagem: **passou**;
- inicializacao dos containers: **passou**;
- health check da API: **passou** com HTTP 200;
- readiness do MongoDB: **passou** com HTTP 200;
- CRUD smoke: criação e listagem retornaram HTTP 201/200;
- persistencia: o registro permaneceu apos reiniciar API e MongoDB.

Durante a execucao foram encontrados e corrigidos dois problemas de runtime:

1. importacao ausente de `Any` e `Dict` no controller de funcionários;
2. parsing da variável `CORS_ALLOWED_ORIGINS` como texto simples no Pydantic Settings.

Comando para iniciar o ambiente apos iniciar o Docker Engine:

```powershell
cd ms-cadastro-funcionario
docker compose up -d --build
docker compose ps
docker compose logs -f app
```

Endpoints principais apos a inicializacao:

```text
GET /health
GET /api/v1/health/
GET /api/v1/health/readiness
GET /docs
```
