# Arquitetura

O serviço organiza o cadastro de funcionários em camadas. O ponto de composição FastAPI está em `app/main.py`; os endpoints versionados começam em `/api/v1`.

```mermaid
flowchart LR
  A[HTTP] --> B[Rotas e schemas]
  B --> C[Controller]
  C --> D[Coordinator e serviço]
  D --> E[Casos de uso]
  E --> F[Contrato AbstractFuncionarioRepository]
  F --> G[FuncionarioRepositoryImpl]
  G --> H[MongoDB]
```

## Responsabilidades

- `app/domain`: entidade `Funcionario`, objetos de valor, regras de domínio, exceções e contrato abstrato de repositório. Não acessa rede ou banco.
- `app/application`: casos de uso, DTOs, serviço e coordenação. Recebe o repositório por construtor.
- `app/infrastructure`: conexão Motor/MongoDB, implementação do repositório, índices e settings.
- `app/presentation`: rotas FastAPI, schemas, controllers e dependências HTTP.
- `app/shared`: middleware, logging e utilitários compartilhados.

## Composição e substituição

`create_app` em `app/main.py` recebe `Settings`, `mongo_factory` e `repository_factory` opcionais. Os providers FastAPI constroem repositório e controller; uma factory de repositório alternativa pode ser armazenada em `app.state.repository_factory`. Essa composição deixa regras de domínio e casos de uso independentes do driver MongoDB.

## Persistência e regras

O banco padrão é `funcionarios_db`; a coleção é `funcionarios`. A infraestrutura inicializa os índices definidos no código. O e-mail é único; e-mail e data de admissão não podem ser alterados; `ativo` indica vínculo ativo em projetos e impede a exclusão enquanto verdadeiro.

Para rotas, campos e códigos HTTP, consulte [api-examples.md](api-examples.md) e a documentação OpenAPI em `/docs`. Para configuração e início, consulte o [README](../README.md).
