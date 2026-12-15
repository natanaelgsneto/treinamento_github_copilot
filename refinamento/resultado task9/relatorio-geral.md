# Task 9 - Preparação para Testabilidade

**Data:** 2026-12-14
**Status:** revisada e documentada
**Especificacao:** [task_9.md](../tasks/task_9.md)

## Pontos de injeção confirmados

### Casos de uso

Os casos de uso recebem `AbstractFuncionarioRepository` por construtor.

Exemplos:

- [criar_funcionario.py](../../ms-cadastro-funcionario/app/application/use_cases/criar_funcionario.py);
- [buscar_funcionario.py](../../ms-cadastro-funcionario/app/application/use_cases/buscar_funcionario.py);
- [listar_funcionarios.py](../../ms-cadastro-funcionario/app/application/use_cases/listar_funcionarios.py);
- [atualizar_funcionario.py](../../ms-cadastro-funcionario/app/application/use_cases/atualizar_funcionario.py);
- [excluir_funcionario.py](../../ms-cadastro-funcionario/app/application/use_cases/excluir_funcionario.py).

O contrato substituível está em [funcionario_repository.py](../../ms-cadastro-funcionario/app/domain/repositories/funcionario_repository.py).

O `FuncionarioApplicationService` e o `ApplicationCoordinator` também recebem o repositório por construtor em [funcionario_service.py](../../ms-cadastro-funcionario/app/application/services/funcionario_service.py) e [coordinator.py](../../ms-cadastro-funcionario/app/application/coordinator.py).

### Endpoints FastAPI

Os routers recebem o controller por dependência FastAPI. A cadeia está documentada em [dependencies.py](../../ms-cadastro-funcionario/app/presentation/api/dependencies/dependencies.py):

```text
router
  -> FuncionarioController
  -> ApplicationCoordinator
  -> FuncionarioApplicationService
  -> casos de uso
  -> AbstractFuncionarioRepository
```

### Factory da aplicação

[app/main.py](../../ms-cadastro-funcionario/app/main.py) permite fornecer settings, uma factory de infraestrutura MongoDB e uma factory de repositório:

```python
create_app(
    settings=settings_alternativas,
    mongo_factory=factory_mongo_alternativa,
    repository_factory=factory_repositorio_alternativa,
)
```

A substituição de repositório ocorre sem modificar casos de uso ou endpoints.

### Recursos externos

MongoDB, Motor e `AsyncIOMotorDatabase` ficam na infraestrutura em [app/infrastructure/](../../ms-cadastro-funcionario/app/infrastructure/).

O domínio e a aplicação referenciam apenas a interface abstrata de repositório. Não há dependência direta de FastAPI, Motor ou MongoDB nas classes de domínio e nos casos de uso.

## Ajustes realizados

- Dependências de aplicação passaram a declarar `AbstractFuncionarioRepository` em vez da implementação MongoDB concreta.
- A factory da aplicação passou a aceitar `repository_factory`.
- Foram removidos logs de request e response do caso de uso base para evitar exposição acidental de dados.
- Foi removida a fábrica `create_for_testing`, que representava um acoplamento específico de testes.
- Foi removido [app/config.py](../../ms-cadastro-funcionario/app/config.py), que duplicava settings fora da configuração central da infraestrutura.
- Foi removida a fábrica `get_test_database_config`, que criava uma configuração específica para testes.
- O logging passa a receber explicitamente as settings da aplicação criada pela factory.
- A dependência MongoDB da API aceita recursos externos substituíveis pelo contrato mínimo `get_database`, sem acoplar-se à classe concreta.

## Limites desta atividade

Conforme a Task 9, nenhum teste automatizado, fixture, mock, dado de teste ou script de validação foi criado nesta atividade.

Os diretórios e arquivos de testes existentes antes desta atividade não foram alterados como parte da implementação de novos testes.

## Diagrama da arquitetura testável

```mermaid
flowchart LR
    A[FastAPI / Endpoints] --> B[FuncionarioController]
    B --> C[ApplicationCoordinator]
    C --> D[FuncionarioApplicationService]
    D --> E[Casos de Uso]
    E --> F[AbstractFuncionarioRepository]
    F -. implementação substituível .-> G[FuncionarioRepositoryImpl]
    G --> H[MongoDB / Motor]

    I[create_app] --> J[Settings alternativas]
    I --> K[MongoInfrastructure alternativa]
    I --> L[RepositoryFactory alternativa]
    J --> C
    K --> G
    L --> F
```

## Relatório de testes e validações

**Data da execução:** 2026-12-15

### Resultado da suíte existente

```mermaid
pie showData
    title Resultado dos testes (193 executados)
    "Aprovados" : 193
    "Falhos" : 0
```

Foram reportados 277 warnings pelo pytest. A suíte terminou com código de saída bem-sucedido.

### Cobertura de código

```mermaid
pie showData
    title Cobertura total da aplicação
    "Coberto" : 60
    "Não coberto" : 40
```

A cobertura foi de 60%, conforme o relatório do `pytest-cov`.

### Outras validações

- Sintaxe Python: válida em 13 módulos da aplicação.
- Docker Compose: configuração válida; os serviços já estavam ativos e saudáveis.
- Health checks e documentação: os endpoints `/health`, `/api/v1/health/`, `/api/v1/health/readiness` e `/docs` responderam HTTP 200.
- `git diff --check`: passou; foi exibido apenas um aviso de finais de linha no `scripts/start_dev.ps1`.
