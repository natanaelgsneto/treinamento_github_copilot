from unittest.mock import AsyncMock, Mock

import pytest

from app.application.dto.requests import BuscarFuncionarioRequest, ListarFuncionariosRequest
from app.application.exceptions import ResourceNotFoundException, ValidationException
from app.application.use_cases.buscar_funcionario import BuscarFuncionarioUseCase
from app.application.use_cases.listar_funcionarios import ListarFuncionariosUseCase
from tests.factories import create_valid_funcionario


def repository_mock():
    repository = Mock()
    repository.buscar_por_id = AsyncMock(return_value=None)
    repository.listar_todos = AsyncMock(return_value=[])
    repository.listar_por_filtros = AsyncMock(return_value=[])
    repository.contar_total = AsyncMock(return_value=0)
    repository.contar_por_filtros = AsyncMock(return_value=0)
    return repository


@pytest.mark.asyncio
async def test_buscar_funcionario_retorna_dto_do_funcionario_encontrado():
    repository = repository_mock()
    funcionario = create_valid_funcionario()
    repository.buscar_por_id.return_value = funcionario

    response = await BuscarFuncionarioUseCase(repository).execute(
        BuscarFuncionarioRequest(funcionario_id=funcionario.id)
    )

    assert response.id == funcionario.id
    assert response.nome_completo == funcionario.nome_completo
    repository.buscar_por_id.assert_awaited_once_with(funcionario.id)


@pytest.mark.parametrize("funcionario_id", [None, "", "   "])
@pytest.mark.asyncio
async def test_buscar_funcionario_rejeita_id_ausente_ou_em_branco(funcionario_id):
    repository = repository_mock()

    with pytest.raises(ValidationException):
        await BuscarFuncionarioUseCase(repository).execute(
            BuscarFuncionarioRequest(funcionario_id=funcionario_id)
        )

    repository.buscar_por_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_buscar_funcionario_ausente_gera_resource_not_found():
    repository = repository_mock()

    with pytest.raises(ResourceNotFoundException) as error:
        await BuscarFuncionarioUseCase(repository).execute(
            BuscarFuncionarioRequest(funcionario_id="employee-123")
        )

    assert error.value.details["identifier"] == "employee-123"
    repository.buscar_por_id.assert_awaited_once_with("employee-123")


@pytest.mark.asyncio
async def test_listar_sem_filtros_usa_listagem_e_contagem_totais():
    repository = repository_mock()
    funcionario = create_valid_funcionario()
    repository.listar_todos.return_value = [funcionario]
    repository.contar_total.return_value = 3

    response = await ListarFuncionariosUseCase(repository).execute(
        ListarFuncionariosRequest(limite=1, offset=1)
    )

    assert response.total == 3
    assert response.skip == 1
    assert response.limit == 1
    assert response.has_next is True
    repository.listar_todos.assert_awaited_once_with(skip=1, limit=1)
    repository.contar_total.assert_awaited_once_with()
    repository.listar_por_filtros.assert_not_awaited()
    repository.contar_por_filtros.assert_not_awaited()


@pytest.mark.asyncio
async def test_listar_com_filtro_inclui_false_e_conta_com_os_mesmos_filtros():
    repository = repository_mock()
    request = ListarFuncionariosRequest(
        departamento="Tecnologia", cargo="Analista", ativo=False, limite=20, offset=0
    )

    await ListarFuncionariosUseCase(repository).execute(request)

    expected_filters = {
        "departamento": "Tecnologia",
        "cargo": "Analista",
        "ativo": False,
    }
    repository.listar_por_filtros.assert_awaited_once_with(
        **expected_filters, skip=0, limit=20
    )
    repository.contar_por_filtros.assert_awaited_once_with(**expected_filters)
    repository.listar_todos.assert_not_awaited()
    repository.contar_total.assert_not_awaited()


@pytest.mark.parametrize("limit", [0, -1, 1001])
@pytest.mark.asyncio
async def test_listar_rejeita_limite_fora_da_faixa(limit):
    repository = repository_mock()

    with pytest.raises(ValidationException):
        await ListarFuncionariosUseCase(repository).execute(
            ListarFuncionariosRequest(limite=limit)
        )

    repository.listar_todos.assert_not_awaited()
    repository.contar_total.assert_not_awaited()


@pytest.mark.asyncio
async def test_listar_rejeita_offset_negativo():
    repository = repository_mock()

    with pytest.raises(ValidationException) as error:
        await ListarFuncionariosUseCase(repository).execute(
            ListarFuncionariosRequest(offset=-1)
        )

    assert error.value.details["field"] == "offset"
    repository.listar_todos.assert_not_awaited()
