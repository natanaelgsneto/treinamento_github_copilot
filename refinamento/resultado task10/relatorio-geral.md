# Relatório Geral — Microserviço de Cadastro de Funcionários

![Task 10 concluída](https://img.shields.io/badge/Task%2010-CONCLU%C3%8DDA-2ea44f?style=for-the-badge)
![193 testes aprovados](https://img.shields.io/badge/testes-193%20aprovados-2ea44f?style=for-the-badge)
![Cobertura 60%](https://img.shields.io/badge/cobertura-60%25-f1c40f?style=for-the-badge)

**Atualizado em:** 2026-12-20
**Projeto:** `ms-cadastro-funcionario`

## 📘 Visão geral

API REST para cadastro e manutenção de funcionários, implementada com FastAPI, Pydantic, Motor e MongoDB. O código está dividido em domínio, aplicação, infraestrutura e apresentação. O banco padrão é `funcionarios_db` e a coleção principal é `funcionarios`.

## 🎨 Linguagens usadas

![Python](https://img.shields.io/badge/Python-principal-3776AB?style=for-the-badge&logo=python&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-scripts%20MongoDB-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![YAML](https://img.shields.io/badge/YAML-Compose%20e%20Kubernetes-CB171E?style=for-the-badge&logo=yaml&logoColor=white)
![Bash](https://img.shields.io/badge/Bash-scripts-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)
![PowerShell](https://img.shields.io/badge/PowerShell-scripts-5391FE?style=for-the-badge&logo=powershell&logoColor=white)

Python implementa a API, domínio e testes. JavaScript aparece no script de inicialização do MongoDB; YAML configura Docker Compose e Kubernetes; Bash e PowerShell são usados nos scripts de apoio.

## 🧰 Requisitos para novos desenvolvedores

### Opção recomendada: Docker Compose

- Git;
- Docker Desktop em execução;
- Docker Compose v2.

Na raiz do repositório, entre na pasta do serviço:

```powershell
cd ms-cadastro-funcionario
Copy-Item .env.example .env
docker compose up -d --build
docker compose ps
```

Endpoints locais:

- API: `http://localhost:8007`
- Swagger: `http://localhost:8007/docs`
- ReDoc: `http://localhost:8007/redoc`
- Mongo Express: `http://localhost:8081`
- MongoDB Compass: `mongodb://localhost:27017`

Para encerrar sem apagar os dados, rode `docker compose down`. `docker compose down -v` remove o volume `mongodb_data` e os dados persistidos.

### Execução da API no host

Requisitos: Python 3.11+, `pip` e Docker Desktop (ou MongoDB local). O container do banco pode ser iniciado separado:

```powershell
cd ms-cadastro-funcionario
docker compose up -d mongodb mongo-express
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements/dev.txt
$env:MONGODB_URL = "mongodb://localhost:27017"
$env:DATABASE_NAME = "funcionarios_db"
$env:API_HOST = "127.0.0.1"
$env:API_PORT = "8000"
python -m uvicorn main:app --reload --host $env:API_HOST --port $env:API_PORT
```

O `.env.example` aponta `MONGODB_URL` para `mongodb://mongodb:27017`, nome do serviço dentro do Compose. Na execução direta no host, configure `mongodb://localhost:27017`.

### Configuração relevante

Settings estão centralizados em `app/infrastructure/config/settings.py`.

| Variável | Padrão da aplicação | Padrão Compose |
|---|---|---|
| `MONGODB_URL` | `mongodb://localhost:27017` | `mongodb://mongodb:27017` |
| `DATABASE_NAME` | `funcionarios_db` | `funcionarios_db` |
| `API_HOST` | `0.0.0.0` | `0.0.0.0` |
| `API_PORT` | `8000` | `8007` |
| `ENVIRONMENT` | `development` | `development` |
| `LOG_LEVEL` | `INFO` | `INFO` |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:3000` | `http://localhost:3000` |

O `.env.example` também lista tamanhos e timeouts do pool MongoDB.

## 🏗️ Arquitetura e pontos de injeção

```text
HTTP -> router/schema -> controller -> coordinator/service -> use case
     -> AbstractFuncionarioRepository -> FuncionarioRepositoryImpl -> MongoDB
```

- `app/domain`: entidade, value objects, regras e contrato abstrato do repositório.
- `app/application`: casos de uso, DTOs, serviços e coordenação.
- `app/infrastructure`: MongoDB/Motor, repositório concreto, índices e Settings.
- `app/presentation`: endpoints, schemas, controllers e dependências FastAPI.
- `app/shared`: middleware e componentes comuns.

Os casos de uso recebem `AbstractFuncionarioRepository` pelo construtor. `create_app` aceita settings, `mongo_factory` e `repository_factory` alternativos. Assim, dependências podem ser substituídas sem conectar o domínio ao framework ou ao MongoDB.

## 🌐 API e regras de negócio

Base URL no Compose: `http://localhost:8007/api/v1`.

| Método | Rota | Resultado principal |
|---|---|---|
| POST | `/funcionarios` | Cria funcionário (`201`). |
| GET | `/funcionarios` | Lista com filtros e paginação. |
| GET | `/funcionarios/{id}` | Busca por ObjectId. |
| PUT | `/funcionarios/{id}` | Atualiza campos editáveis. |
| DELETE | `/funcionarios/{id}` | Exclui (`204`), se permitido. |
| POST | `/funcionarios/validar/email?email=...` | Verifica disponibilidade de e-mail. |
| POST | `/funcionarios/validar/cpf?cpf=...` | Valida CPF. |
| GET | `/health/` | Estado da aplicação e do banco. |
| GET | `/health/liveness` | Liveness. |
| GET | `/health/readiness` | Readiness. |

Cadastro exige `nome_completo`, `email`, `cargo` e `data_admissao`. `telefone`, `departamento` e `salario` são opcionais. `ativo` inicia como `false`. E-mail deve ser único. E-mail e data de admissão são imutáveis. Funcionário com `ativo=true` não pode ser excluído.

Listagem aceita `departamento`, `cargo`, `skip` (padrão 0) e `limit` (padrão 10, máximo 100). `page` e `size` são parâmetros legados. Os códigos de erro mais comuns são `400` para ID/regra inválida, `404` para não encontrado, `409` para duplicidade ou exclusão impedida e `422` para validação.

## 🛠️ Orientações para implementação

### Nova rota

1. Adicione ou ajuste o schema em `app/presentation/schemas/`.
2. Implemente o comportamento em `app/application/use_cases/`; injete o contrato de repositório pelo construtor.
3. Atualize serviço/coordenador se o fluxo atual precisar coordenar o novo caso de uso.
4. Adicione método no controller em `app/presentation/api/controllers/`.
5. Declare rota, dependência FastAPI, resposta e tratamento de exceções em `app/presentation/api/v1/funcionarios.py` ou router apropriado.
6. Atualize `/docs` automaticamente via schemas e inclua exemplo nesta documentação ou em `docs/api-examples.md`.

### Novo filtro de listagem

1. Adicione parâmetro `Query` ao endpoint de listagem.
2. Transporte-o pelo schema de consulta, DTO, controller, serviço e caso de uso.
3. Atualize a assinatura de `AbstractFuncionarioRepository` em `app/domain/repositories/funcionario_repository.py`.
4. Implemente o critério no repositório MongoDB em `app/infrastructure/repositories/funcionario_repository_impl.py`.
5. Documente combinação com filtros existentes, valores permitidos e paginação.

Regras de negócio permanecem em domínio/aplicação; acesso ao MongoDB permanece na infraestrutura.

## 🧪 Testes existentes e execução

Há arquivos de teste existentes em `tests/`, distribuídos entre aplicação, domínio, infraestrutura e apresentação. Dependências de desenvolvimento, incluindo pytest, estão em `requirements/dev.txt`. Para executar a suíte:

```powershell
python -m pip install -r requirements/dev.txt
python -m pytest tests
```

O `pytest.ini` configura execução resumida e relatório de cobertura no terminal. Este relatório não afirma cobertura ou aprovação dos testes sem uma execução bem-sucedida.

### Execução nesta atualização

Foi tentado:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -q
```

> 🟢 **Resultado: 193 testes aprovados, 0 falhos; cobertura reportada: 60%.** O primeiro acesso padrão ao interpretador foi bloqueado pelo sandbox (`Access is denied`); com a execução autorizada, a suíte terminou com código de saída `0`. A cobertura é o resultado desta execução e pode variar com alterações futuras.

## 📚 Documentação relacionada

- Guia principal e setup: [README.md](../../ms-cadastro-funcionario/README.md).
- Exemplos de API: [api-examples.md](../../ms-cadastro-funcionario/docs/api-examples.md).
- Arquitetura: [architecture.md](../../ms-cadastro-funcionario/docs/architecture.md).
- Comandos Docker: [COMANDOS_DOCKER.md](../../ms-cadastro-funcionario/COMANDOS_DOCKER.md).
