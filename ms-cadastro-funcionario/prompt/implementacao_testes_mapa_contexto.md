# Testes Unitários — ms-cadastro-funcionario

> **Objetivo:** orientar a criação e manutenção de testes unitários isolados para o microserviço, respeitando a arquitetura e as APIs existentes no projeto.

## Regras de isolamento

- Testar apenas código do processo; não conectar a MongoDB, rede, serviços externos ou containers.
- Não iniciar Uvicorn nem Docker durante os testes.
- Mockar o repositório ao testar casos de uso e mockar a coleção Motor ao testar o repositório.
- Usar `unittest.mock.AsyncMock` para métodos assíncronos e verificar chamadas com `assert_awaited_*`.
- Usar `monkeypatch` para variáveis de ambiente em testes de configuração.
- Seguir Arrange–Act–Assert, usar nomes descritivos e parametrizar cenários relacionados.
- **“Sem I/O” significa sem I/O externo.** Pytest e coverage podem criar artefatos locais, como `.coverage`, `.pytest_cache` e `htmlcov`.

## Estrutura existente

Não recrie arquivos ou diretórios que já existem. A suíte unitária atual está organizada assim:

```text
tests/
├── unit/
│   ├── application/
│   ├── domain/
│   ├── infrastructure/
│   └── presentation/
├── conftest.py
├── factories.py
└── mocks.py
```

Há também testes em `tests/application/`; mantenha-os fora da execução quando a tarefa exigir estritamente apenas `tests/unit/`.

## Ferramentas e configuração

O projeto já declara `pytest`, `pytest-asyncio`, `pytest-cov` e `httpx` em `requirements/dev.txt`. `AsyncMock` e `MagicMock` vêm da biblioteca padrão. `pytest-mock` não está declarado e só deve ser adicionado se um teste realmente precisar do fixture `mocker`.

`pytest.ini` já configura cobertura, `strict-markers` e `asyncio_mode = auto`; `.coveragerc` já configura os relatórios. **Não substitua esses arquivos por configurações simplificadas.** Com `asyncio_mode = auto`, não é necessário criar uma fixture `anyio_backend` para os testes que usam `pytest-asyncio`.

## APIs reais do projeto

Use estes nomes ao escrever testes; não invente uma API paralela:

- Domínio: `Funcionario`, `Email`, `Cargo`, `Telefone` e `DadosInvalidosException`.
- Fábricas existentes: `tests.factories.create_valid_funcionario` e `tests.factories.create_valid_create_schema`.
- Schemas de apresentação: `FuncionarioCreateSchema` e `FuncionarioUpdateSchema`, em `app.presentation.schemas.funcionario_schemas`.
- Casos de uso: `CriarFuncionarioUseCase`, `BuscarFuncionarioUseCase`, `ListarFuncionariosUseCase`, `AtualizarFuncionarioUseCase` e `ExcluirFuncionarioUseCase`. Eles recebem requests de `app.application.dto.requests` e expõem `execute(request)`.
- Repositório: `FuncionarioRepositoryImpl(collection)` implementa `salvar`, `buscar_por_id`, `buscar_por_email`, `listar_todos`, `listar_por_filtros`, `atualizar`, `excluir` e operações de contagem.
- Exceções da aplicação incluem `ValidationException`, `BusinessRuleException`, `ResourceNotFoundException` e `DuplicateResourceException`.
- Endpoints de funcionários usam o router em `app.presentation.api.v1.funcionarios`; o prefixo do router API v1 é `/api/v1`.

IDs comuns são suficientes em testes puros de domínio ou aplicação. Testes do repositório que consultam, atualizam ou excluem por ID devem usar strings válidas de `bson.ObjectId`, pois a implementação converte esses IDs antes de consultar o MongoDB.

## Fixtures e mocks

### Configuração por ambiente

Atualize a fixture `env_vars` existente em `tests/conftest.py` se um teste de configuração precisar de variáveis isoladas. Os nomes lidos por `Settings` são `MONGODB_URL` e `DATABASE_NAME` (além das configurações `MONGODB_*` definidas em `app.infrastructure.config.settings`). Como `get_settings()` é cacheado, limpe o cache antes e depois do teste:

```python
import pytest

from app.infrastructure.config.settings import get_settings


@pytest.fixture
def env_vars(monkeypatch):
    monkeypatch.setenv("MONGODB_URL", "mongodb://fake-test-uri:27017")
    monkeypatch.setenv("DATABASE_NAME", "fake-test-database")
    monkeypatch.setenv("ENVIRONMENT", "testing")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()
```

Esses valores não substituem mocks: nenhum teste deve criar um cliente Motor usando essa URI.

### Coleção Motor

`find()` do Motor é síncrono e retorna um cursor. O encadeamento `sort()`, `skip()` e `limit()` também é síncrono; `to_list()` é assíncrono. Portanto, não configure `find` como `AsyncMock`.

```python
import pytest
from unittest.mock import AsyncMock, MagicMock, Mock


@pytest.fixture
def motor_collection_mock():
    collection = MagicMock()
    collection.find_one = AsyncMock(return_value=None)
    collection.insert_one = AsyncMock()
    collection.update_one = AsyncMock()
    collection.delete_one = AsyncMock()
    collection.count_documents = AsyncMock(return_value=0)

    cursor = MagicMock()
    cursor.sort.return_value = cursor
    cursor.skip.return_value = cursor
    cursor.limit.return_value = cursor
    cursor.to_list = AsyncMock(return_value=[])
    collection.find = Mock(return_value=cursor)
    return collection
```

Configure o retorno necessário em cada teste. Por exemplo, `insert_one` deve retornar um mock com `inserted_id` ao testar `salvar`; resultados de `update_one` e `delete_one` também devem expor os atributos que a implementação consulta.

O mock de repositório em `tests/mocks.py` usa os métodos do contrato atual e pode ser reutilizado nos casos de uso. Não use `FuncionarioUseCaseMock` nem exemplos com `get_by_id`, `create`, `update` ou `delete`: esses nomes não correspondem à aplicação atual.

## Testes por camada

### Domínio

Teste entidades, value objects, exceções e regras de negócio sem Pydantic, banco ou mocks externos. Use a factory existente ou o método `Funcionario.criar()`. Um email inválido, por exemplo, deve ser testado no value object:

```python
import pytest

from app.domain.entities.value_objects import Email
from app.domain.exceptions.funcionario_exceptions import DadosInvalidosException


def test_email_invalido_levanta_excecao_de_dominio():
    with pytest.raises(DadosInvalidosException):
        Email("email-invalido")
```

Não passe strings de email ou cargo diretamente ao construtor `Funcionario`: ele espera os value objects `Email` e `Cargo`. Para criação a partir de strings, use `Funcionario.criar()`.

### Aplicação

Teste cada caso de uso chamando `execute(request)` e fornecendo um repositório mockado. Para criação, use `CriarFuncionarioRequest`; valide o retorno e interações relevantes com `buscar_por_email` e `salvar`. Cubra, conforme a regra de negócio, sucesso, dados inválidos, email duplicado e funcionário não encontrado.

```python
import pytest
from datetime import date

from app.application.dto.requests import CriarFuncionarioRequest
from app.application.use_cases.criar_funcionario import CriarFuncionarioUseCase
from tests.mocks import FuncionarioRepositoryMock


@pytest.mark.asyncio
async def test_cria_funcionario_com_sucesso():
    repository = FuncionarioRepositoryMock()
    use_case = CriarFuncionarioUseCase(funcionario_repository=repository)
    request = CriarFuncionarioRequest(
        nome_completo="João Silva Santos",
        email="joao@empresa.com",
        cargo="Desenvolvedor",
        data_admissao=date(2023, 1, 15),
    )

    response = await use_case.execute(request)

    assert response.nome_completo == "João Silva Santos"
    assert await repository.buscar_por_email("joao@empresa.com") is not None
```

Se o teste precisar verificar uma falha específica do repositório, configure o método assíncrono com `AsyncMock(side_effect=...)`; não substitua a regra de negócio do caso de uso por um mock do próprio caso de uso.

### Infraestrutura

Instancie `FuncionarioRepositoryImpl` com `motor_collection_mock`. Verifique filtros e documentos enviados sem executar operação real. Para chamadas assíncronas, prefira `assert_awaited_once_with(...)`; para `find()`, use `assert_called_once_with(...)`, pois a chamada é síncrona.

Use IDs `ObjectId` nos cenários de busca, atualização e exclusão. Teste também conversões e erros MongoDB mapeados para exceções do domínio. Nunca crie `AsyncIOMotorClient` nem use uma conexão local nesses testes.

### Apresentação

Teste schemas diretamente para validação de payloads. Para exercitar endpoints, use `TestClient` em um app FastAPI criado no teste, incluindo `api_router` de `app.presentation.api.v1`, e sobrescreva `get_funcionario_controller` de `app.presentation.api.dependencies.dependencies`. Limpe `dependency_overrides` ao final do teste.

O override do controller deve impedir que a cadeia real de dependências alcance o repositório ou o MongoDB. O prefixo esperado é `/api/v1/funcionarios/`; as respostas de sucesso seguem os schemas de resposta da API. Não use dependências fictícias como `router.create_funcionario` ou `router.get_funcionario`.

## Execução e cobertura

Execute os comandos a partir de `ms-cadastro-funcionario/`:

```bash
# Somente testes unitários
python -m pytest tests/unit/

# Relatório HTML de cobertura (grava artefatos locais em htmlcov/)
python -m pytest tests/unit/ --cov-report=html
```

A configuração atual já gera o relatório de terminal com a cobertura. Instale dependências de desenvolvimento somente se estiverem ausentes:

```bash
pip install -r requirements/dev.txt
```

Trate percentuais de cobertura como uma meta acordada para o projeto, não como motivo para adicionar testes sem valor. Priorize regras de negócio, caminhos de erro e interações relevantes com dependências mockadas; não declare cobertura implementada antes de executar e conferir os relatórios.

## Checklist antes de concluir

- [ ] Os testes novos estão em `tests/unit/` e não duplicam testes existentes.
- [ ] Nenhum teste abre conexão, socket, cliente Motor real, Docker ou servidor.
- [ ] Os métodos assíncronos são aguardados e suas chamadas verificadas com `assert_awaited_*`.
- [ ] `find()` e o cursor do Motor estão mockados com a interface síncrona/assíncrona correta.
- [ ] Testes de apresentação substituem a dependência do controller e limpam overrides.
- [ ] Imports, nomes dos métodos, schemas e exceções correspondem ao código atual.
- [ ] `python -m pytest tests/unit/` passa sem depender de serviços externos.
