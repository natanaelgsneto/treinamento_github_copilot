# Task 6 — execução e mapeamento teórico

**Data:** 2026-12-13
**Status:** implementada e validada
**Especificação:** [task_6.md](../tasks/task_6.md)

Este documento registra a correspondência entre os requisitos da Task 6 e a implementação para facilitar a continuidade do trabalho na próxima atividade. Ele é específico da Task 6; o [relatório existente](../../ms-cadastro-funcionario/test_case_use_completed.md) continua registrando a execução de `tests/application/test_use_cases.py`.

## Diagrama do fluxo CRUD

```mermaid
flowchart TD
    Client[Cliente HTTP] --> Router[Router /api/v1/funcionarios]
    Router --> Schema[Schema e validação HTTP]
    Schema --> Controller[Controller injetado via Depends]
    Controller --> Service[Coordinator e serviço de aplicação]
    Service --> UseCase[Use case da operação CRUD]
    UseCase --> Port[Contrato abstrato do repositório]
    Port --> Repository[Implementação MongoDB]
    Repository --> Database[(MongoDB)]
    Database --> Response[DTO de resposta]
    Response --> Controller
    Controller --> Router
    Router --> Client

    UseCase -. Exceção conhecida propagada .-> Mapping[Mapeamento HTTP na rota]
    Mapping --> Client
    UseCase -. Falha inesperada .-> Handler[Handler global registra log e retorna 500]
    Handler --> Client
```

## Mapeamento requisito → implementação

- **Rotas CRUD sob `/api/v1`:** o router de versão em [api/v1/__init__.py](../../ms-cadastro-funcionario/app/presentation/api/v1/__init__.py) registra o recurso. [funcionarios.py](../../ms-cadastro-funcionario/app/presentation/api/v1/funcionarios.py) expõe `POST` e `GET /funcionarios`, e `GET`, `PUT` e `DELETE /funcionarios/{funcionario_id}`.
- **Schemas e contratos HTTP:** criação, atualização, consulta e respostas usam schemas da apresentação; as operações definem response models, status de sucesso e documentação dos erros.
- **Filtros e paginação:** a listagem aceita `departamento`, `cargo`, `skip` e `limit`. `page` e `size` seguem aceitos como parâmetros legados depreciados.
- **Injeção de dependências:** [dependencies.py](../../ms-cadastro-funcionario/app/presentation/api/dependencies/dependencies.py) fornece a cadeia banco → repositório → coordinator → controller. As rotas recebem o controller via `Depends`; não consultam coleções MongoDB diretamente.
- **Delegação para a aplicação:** o controller converte schemas em DTOs e chama o serviço da aplicação; os casos de uso executam as operações usando o contrato do repositório.
- **Erros conhecidos:** as rotas mapeiam validação, duplicidade, ausência de funcionário e bloqueio de exclusão para status HTTP apropriados.
- **Falhas inesperadas:** o handler genérico em [exception_handler.py](../../ms-cadastro-funcionario/app/presentation/api/middleware/exception_handler.py) registra a exceção com stack trace e responde HTTP 500 com mensagem genérica. Os métodos CRUD do controller deixam essas falhas propagarem.
- **Controller focado:** helpers de logging sem uso e um health check genérico redundante foram removidos do controller de funcionários; os health checks permanecem nos módulos próprios.
- **Restrição de escopo:** nenhum teste foi criado para cumprir a Task 6; somente os testes existentes foram executados como validação.

## Validação executada

- `python -m pytest tests\unit -q`: **187 testes passaram**, nenhum falhou; cobertura total indicada pelo pytest-cov: **50%**.
- Verificação do OpenAPI: **passou**; confirmou os cinco métodos CRUD, filtros, parâmetros de paginação e respostas de erro HTTP 500.
- `git diff --check`: **passou**.
- Aviso não impeditivo: o Starlette sinaliza a depreciação de `HTTP_422_UNPROCESSABLE_ENTITY`.

A suíte é unitária e não substitui uma validação HTTP integrada com MongoDB em execução.

## Contexto para a próxima atividade

1. Requisitos de origem: [task_6.md](../tasks/task_6.md).
2. Rotas e contratos: [funcionarios.py](../../ms-cadastro-funcionario/app/presentation/api/v1/funcionarios.py).
3. Composição de dependências: [dependencies.py](../../ms-cadastro-funcionario/app/presentation/api/dependencies/dependencies.py).
4. Conversão entre camada HTTP e aplicação: [funcionario_controller.py](../../ms-cadastro-funcionario/app/presentation/api/controllers/funcionario_controller.py).
5. Serviço com operações de funcionário: [funcionario_service.py](../../ms-cadastro-funcionario/app/application/services/funcionario_service.py).
6. Registro dos routers da versão: [api/v1/__init__.py](../../ms-cadastro-funcionario/app/presentation/api/v1/__init__.py).

Para repetir a validação unitária, execute na pasta `ms-cadastro-funcionario`:

```powershell
.\.venv\Scripts\python.exe -m pytest tests\unit -q
```
