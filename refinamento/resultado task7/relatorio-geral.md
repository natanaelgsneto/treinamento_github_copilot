# Task 7 - Integração e Ciclo de Vida

**Data:** 2026-12-14
**Status:** implementada e validada
**Especificacao:** [task_7.md](../tasks/task_7.md)

## Resumo

A Task 7 integrou a aplicacao FastAPI com os recursos MongoDB e consolidou o ciclo de vida do microservico.

As principais entregas foram:

- factory central `create_app()` em [app/main.py](../../ms-cadastro-funcionario/app/main.py);
- ponto de entrada compativel em [main.py](../../ms-cadastro-funcionario/main.py);
- recursos MongoDB associados a `app.state`, em [app/infrastructure/dependencies.py](../../ms-cadastro-funcionario/app/infrastructure/dependencies.py);
- lifecycle com inicializacao e encerramento em [app/main.py](../../ms-cadastro-funcionario/app/main.py);
- health checks baseados em operacao real de ping do MongoDB;
- handlers centralizados de excecoes registrados na factory;
- logging HTTP sem corpo ou parametros de consulta;
- routers CRUD e health registrados sob `/api/v1`.

## Factory e configuracao

`create_app()` recebe settings e uma factory opcional de infraestrutura. Isso permite configurar diferentes dependencias sem modificar as regras de negocio ou criar singletons globais.

Os recursos MongoDB sao armazenados em `app.state.mongo` e existem apenas no contexto da instancia da aplicacao. O lifespan:

1. cria o cliente Motor;
2. executa `ping`;
3. inicializa os indices da colecao;
4. mantem os recursos durante a execucao;
5. fecha o cliente no encerramento;
6. limpa os recursos mesmo quando a inicializacao falha.

## Health check

Os endpoints `/api/v1/health/`, `/api/v1/health/readiness`, `/api/v1/health/deep` e `/health` verificam a conectividade real com MongoDB.

Comportamento adotado:

- banco respondendo ao ping: status `healthy`;
- banco indisponivel ou nao inicializado: status `unhealthy`;
- readiness retorna `503` quando o banco nao esta pronto;
- o health principal nao representa a aplicacao como saudavel quando o banco falha.

## Logging e excecoes

O logging da aplicacao usa o nivel definido por settings e o formato estruturado existente. O middleware HTTP:

- registra metodo e path;
- gera e retorna correlation ID;
- registra tempo e status da resposta;
- nao registra body;
- nao registra query parameters;
- nao registra headers.

Os handlers registrados cobrem excecoes de aplicacao, validacao, regras de negocio, recursos nao encontrados, duplicidades, operacoes nao autorizadas, HTTP e falhas inesperadas.

As respostas genericas evitam expor detalhes internos de excecoes para o cliente.

## Dependencias

A cadeia de funcionamento permanece:

```text
Router
  -> Controller
  -> ApplicationCoordinator
  -> Use cases
  -> FuncionarioRepository
  -> Colecao MongoDB
```

As dependencias HTTP passam a obter o banco pela instancia da aplicacao, evitando estado MongoDB compartilhado entre instancias de `FastAPI`.

## Validacao executada

- Suite unitaria existente: **187 testes passaram**.
- Cobertura indicada pelo pytest-cov: **58%**.
- `git diff --check`: deve ser executado antes do commit.
- Nenhum teste novo foi criado para atender a Task 7.

Comando utilizado:

```powershell
cd ms-cadastro-funcionario
.\.venv\Scripts\python.exe -m pytest tests\unit -q
```

## Base para implementacoes seguintes

Proximas atividades podem reutilizar:

- `create_app(settings=..., mongo_factory=...)` para configuracao e testes;
- `app.state.mongo` para dependencias de infraestrutura da instancia;
- `MongoInfrastructure` para outras conexoes ou gerenciadores;
- handlers em `app/presentation/api/middleware/exception_handler.py`;
- logging em `app/shared/logging/logger.py`;
- health em `app/presentation/api/v1/health.py`.

Para uma futura integracao HTTP real, execute a aplicacao com MongoDB ativo e use:

```text
GET /api/v1/health/
GET /api/v1/health/readiness
GET /health
GET /docs
```
