# Microserviço de Cadastro de Funcionários

API REST para cadastrar, consultar, atualizar e excluir funcionários. O serviço usa FastAPI, Pydantic e MongoDB com Motor, organizado em camadas de domínio, aplicação, infraestrutura e apresentação.

## O que o serviço faz

- Cria e consulta funcionários, com filtros por departamento e cargo e paginação.
- Atualiza os campos permitidos e protege e-mail e data de admissão contra alteração.
- Impede e-mails duplicados.
- Impede a exclusão de funcionário marcado como ativo em projetos.
- Expõe endpoints de saúde e documentação OpenAPI.

O banco padrão é `funcionarios_db`; os documentos ficam na coleção `funcionarios`.

## Requisitos

Para o ambiente recomendado:

- Git;
- Docker Desktop com Docker Compose v2.

Para executar a API diretamente no computador, instale Python 3.11 ou superior e `pip`, e mantenha um MongoDB acessível na porta configurada.

## Setup do zero com Docker Compose

1. Clone o repositório e entre no diretório do serviço:

   ```powershell
   git clone <url-do-repositorio>
   cd treinamento_github_copilot\ms-cadastro-funcionario
   ```

2. Crie a configuração local a partir do exemplo:

   ```powershell
   Copy-Item .env.example .env
   ```

3. Inicie a API, o MongoDB e o mongo-express:

   ```powershell
   docker compose up -d --build
   docker compose ps
   ```

4. Acesse os serviços:

   - API: `http://localhost:8007`
   - Swagger/OpenAPI: `http://localhost:8007/docs`
   - ReDoc: `http://localhost:8007/redoc`
   - mongo-express: `http://localhost:8081`
   - MongoDB para Compass: `mongodb://localhost:27017`

O mongo-express está sem autenticação e deve ser usado apenas localmente. O MongoDB usa o volume nomeado `mongodb_data`; `docker compose down` preserva os dados. `docker compose down -v` remove também o volume e os dados.

Comandos úteis:

```powershell
docker compose logs -f app
docker compose logs -f mongodb
docker compose exec mongodb mongosh funcionarios_db
docker compose down
```

No `mongosh`, liste funcionários com `db.funcionarios.find().pretty()`.

## Execução local da API no host

É possível rodar a API fora do Docker e manter MongoDB e mongo-express em containers. Na pasta do serviço:

```powershell
docker compose up -d mongodb mongo-express
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:MONGODB_URL = "mongodb://localhost:27017"
$env:DATABASE_NAME = "funcionarios_db"
$env:API_HOST = "127.0.0.1"
$env:API_PORT = "8000"
python -m uvicorn main:app --reload --host $env:API_HOST --port $env:API_PORT
```

Acesse `http://localhost:8000/docs`. O `.env.example` usa `mongodb://mongodb:27017`, nome DNS correto dentro da rede Compose. Ao executar a API no host, use `mongodb://localhost:27017`, como no comando acima.

## Executar os testes existentes

Os testes existentes ficam em `tests/`, agrupados em domínio, aplicação, infraestrutura e apresentação. Para instalar também as dependências de desenvolvimento e executar a suíte completa:

```powershell
python -m pip install -r requirements/dev.txt
python -m pytest tests
```

O `pytest.ini` configura saída resumida e cobertura no terminal. Um resumo de cobertura depende de a suíte terminar com sucesso; não representa garantia de cobertura futura. Em um ambiente virtual já criado, ative-o antes de instalar e executar os comandos.

## Configuração

As configurações são centralizadas em `app/infrastructure/config/settings.py` e carregadas do ambiente ou de `.env`.

| Variável | Padrão da aplicação | Observação |
|---|---|---|
| `MONGODB_URL` | `mongodb://localhost:27017` | No Compose, o serviço `app` recebe `mongodb://mongodb:27017`. |
| `DATABASE_NAME` | `funcionarios_db` | Banco selecionado pela aplicação. |
| `API_HOST` | `0.0.0.0` | Interface de rede do servidor. |
| `API_PORT` | `8000` | No `.env.example` e no Compose, `8007`. |
| `API_VERSION` | `v1` | Prefixo da API versionada. |
| `ENVIRONMENT` | `development` | Valores aceitos: `development`, `production`, `testing`. |
| `DEBUG` | `false` | Ativa modo de depuração. |
| `LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL`. |
| `CORS_ALLOWED_ORIGINS` | `http://localhost:3000` | Origens separadas por vírgula. |
| `MONGODB_MAX_POOL_SIZE` | `10` | Máximo de conexões no pool. |
| `MONGODB_MIN_POOL_SIZE` | `1` | Mínimo de conexões no pool. |
| `MONGODB_MAX_IDLE_TIME_MS` | `30000` | Tempo máximo ocioso de conexão. |
| `MONGODB_CONNECT_TIMEOUT_MS` | `5000` | Timeout de conexão. |
| `MONGODB_SERVER_SELECTION_TIMEOUT_MS` | `5000` | Timeout para seleção do servidor. |

## Arquitetura e fluxo da requisição

```text
HTTP -> Router/Schema -> Controller -> Coordinator/Service -> Use Case
     -> AbstractFuncionarioRepository -> FuncionarioRepositoryImpl -> MongoDB
```

- `app/presentation`: rotas FastAPI, schemas HTTP, controllers e dependências.
- `app/application`: casos de uso, DTOs, serviços e coordenação do fluxo.
- `app/domain`: entidade `Funcionario`, objetos de valor, regras de negócio, exceções e contrato do repositório.
- `app/infrastructure`: MongoDB/Motor, repositório concreto, índices e configurações externas.
- `app/shared`: recursos compartilhados, como logging e middleware.

Os casos de uso recebem `AbstractFuncionarioRepository` por construtor. Os routers recebem controllers por dependências FastAPI. `create_app` em `app/main.py` aceita configurações alternativas e factories de infraestrutura e repositório. Esses pontos permitem substituir dependências em futuras verificações sem conectar domínio e aplicação ao FastAPI ou ao MongoDB.

## API e regras de negócio

Base URL no Compose: `http://localhost:8007/api/v1`. Consulte `/docs` para schemas e respostas detalhadas.

| Método | Rota | Função |
|---|---|---|
| `POST` | `/funcionarios` | Criar funcionário (`201`). |
| `GET` | `/funcionarios` | Listar, filtrar e paginar. |
| `GET` | `/funcionarios/{id}` | Buscar por ObjectId de 24 caracteres. |
| `PUT` | `/funcionarios/{id}` | Atualizar campos permitidos. |
| `DELETE` | `/funcionarios/{id}` | Excluir se não estiver ativo (`204`). |
| `POST` | `/funcionarios/validar/email?email=...` | Verificar disponibilidade de e-mail. |
| `POST` | `/funcionarios/validar/cpf?cpf=...` | Validar CPF. |
| `GET` | `/health/` | Health check completo. |
| `GET` | `/health/liveness` | Verificar se a aplicação está executando. |
| `GET` | `/health/readiness` | Verificar prontidão, incluindo MongoDB. |
| `GET` | `/health/metrics` | Consultar métricas do serviço. |
| `GET` | `/health/version` | Consultar informações de versão. |
| `GET` | `/health/deep` | Health check detalhado. |

As rotas acima são relativas a `/api/v1`, exceto `/docs`, `/redoc` e o health check simples `/health` na raiz.

### Campos de funcionário

Obrigatórios ao criar: `nome_completo`, `email`, `cargo` e `data_admissao`. Opcionais: `telefone`, `departamento` e `salario`. `ativo` é booleano e inicia como `false`. A resposta inclui também `id`, `created_at` e `updated_at`.

E-mail duplicado retorna `409`; corpo ou parâmetros inválidos retornam `422`; ID inválido retorna `400`; funcionário inexistente retorna `404`; exclusão bloqueada por `ativo=true` retorna `409`.

### Filtros e paginação

`GET /api/v1/funcionarios` aceita `departamento`, `cargo`, `skip` e `limit`. `skip` começa em `0`; `limit` tem padrão `10` e máximo `100`. Os parâmetros `page` e `size` ainda são aceitos para compatibilidade e estão obsoletos.

```http
GET /api/v1/funcionarios?skip=0&limit=10
GET /api/v1/funcionarios?departamento=Tecnologia&cargo=Desenvolvedor
```

## Como implementar uma rota

Antes de alterar código, confira o comportamento das rotas próximas em `app/presentation/api/v1/` e os schemas existentes.

1. **Defina o contrato HTTP** em `app/presentation/schemas/`: campos, obrigatoriedade, limites e validações da entrada/saída.
2. **Implemente o comportamento** em `app/application/use_cases/`, recebendo o contrato `AbstractFuncionarioRepository` pelo construtor. Mantenha regras de negócio no domínio quando forem regras da entidade.
3. **Conecte a aplicação**: se necessário, atualize o serviço em `app/application/services/`, o coordenador em `app/application/coordinator.py` e o controller em `app/presentation/api/controllers/`.
4. **Declare a rota** em `app/presentation/api/v1/funcionarios.py` com método, caminho, schema de resposta e mapeamento explícito das exceções para HTTP.
5. **Use injeção FastAPI** para receber controller/dependências; não crie conexão MongoDB dentro da rota.
6. **Documente** método, caminho, parâmetros, status HTTP e exemplo realista no README ou em `docs/api-examples.md`.

O fluxo esperado é rota → controller → aplicação → caso de uso → contrato de repositório. A implementação concreta continua na infraestrutura.

## Como adicionar um filtro

Para um filtro em `GET /funcionarios`, siga o caminho completo da requisição:

1. Declare o parâmetro e suas restrições em `app/presentation/api/v1/funcionarios.py` usando `Query`.
2. Inclua o campo no schema/query DTO de apresentação em `app/presentation/schemas/` e no DTO de consulta da aplicação em `app/application/dto/requests.py`.
3. Passe o valor pelo controller, serviço e caso de uso de listagem sem transformar regra de negócio em detalhe MongoDB.
4. Atualize a assinatura do contrato em `app/domain/repositories/funcionario_repository.py`.
5. Implemente a condição em `app/infrastructure/repositories/funcionario_repository_impl.py`, preservando os filtros já existentes.
6. Atualize os exemplos e a referência em `/docs`; verifique limites, valores vazios, combinação de filtros e paginação.

## Documentação relacionada

- [Exemplos de chamadas](docs/api-examples.md)
- [Arquitetura](docs/architecture.md)
- [Operação local](COMANDOS_DOCKER.md)
- [Configuração de variáveis](.env.example)
- Documentação interativa gerada pela aplicação: `http://localhost:8007/docs`
