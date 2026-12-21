# Relatório de execução dos testes unitários

## Identificação

- **Data:** 21/12/2026
- **Projeto:** `ms-cadastro-funcionario`
- **Escopo:** `tests/unit/`
- **Comando:** `python -m pytest tests/unit/ --maxfail=0 --cov-report=xml:coverage.xml --cov-report=html:htmlcov --junitxml=test-reports/pytest.xml --html=test-reports/pytest-report.html --self-contained-html`
- **Ambiente:** container temporário Python 3.11.18; dependências instaladas a partir de `requirements/dev.txt`.
- **Isolamento:** não foram iniciados Uvicorn, MongoDB ou serviços externos. Repositórios e dependências de I/O foram mockados nos testes unitários.

## Resultado

- **299 testes aprovados**
- **0 falhas**
- **0 erros de coleta**
- **119 avisos**
- **Cobertura total:** 70% (3.074 statements; 928 não cobertos)

## Cobertura em áreas trabalhadas

- `app/application/validators.py`: **100%**
- `app/application/use_cases/buscar_funcionario.py`: **100%**
- `app/application/use_cases/listar_funcionarios.py`: **100%**
- `app/application/use_cases/atualizar_funcionario.py`: **97%**
- `app/application/use_cases/excluir_funcionario.py`: **92%**
- `app/presentation/api/v1/funcionarios.py`: **97%**
- `app/presentation/api/controllers/funcionario_controller.py`: **96%**
- `app/infrastructure/database/models.py`: **94%**
- `app/presentation/schemas/funcionario_schemas.py`: **97%**
- `app/presentation/schemas/health_schemas.py`: **99%**

## Lacunas principais

- `app/presentation/api/middleware/exception_handler.py`: 28%
- `app/infrastructure/database/connection.py`: 31%
- `app/infrastructure/database/database_manager.py`: 34%
- `app/presentation/api/v1/funcionarios.py`: 36%
- `app/presentation/api/dependencies/dependencies.py`: 43%
- `app/presentation/api/middleware/logging_middleware.py`: 55%

## Relatórios gerados

- `test-reports/pytest-report.html`: resultado detalhado por teste.
- `test-reports/pytest.xml`: relatório JUnit.
- `htmlcov/index.html`: relatório navegável de cobertura.
- `coverage.xml`: cobertura para integração com SonarQube.

## Alterações desta rodada

- Adicionados testes isolados para validadores de CPF, email, telefone, datas, salário e nome.
- Adicionados testes para busca e listagem, incluindo filtros, paginação e parâmetros inválidos.
- Adicionados testes para cenários de erro em atualização e exclusão.
- Adicionados testes HTTP das rotas de funcionários com `TestClient`, overrides do controller, respostas e mapeamento de exceções.
- Adicionados testes isolados do controller para conversões de DTO/schema, filtros, limpeza de campos opcionais, confirmação de exclusão e propagação de exceções.
- Os novos testes encontraram um problema no `TelefoneValidator`: a regex não aceitava hífen nos formatos previstos e o método não retornava sempre um `bool`. A validação foi ajustada e a suíte passou.

## Observações

- `pytest-html` foi instalado apenas no container temporário para gerar o relatório HTML; não foi adicionado às dependências do projeto.
- A cobertura total é uma métrica diferente da cobertura de código novo do Quality Gate do SonarQube.
- A análise do SonarQube não foi executada nesta rodada.
