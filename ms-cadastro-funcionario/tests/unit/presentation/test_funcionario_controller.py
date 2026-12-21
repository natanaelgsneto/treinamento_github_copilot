from unittest.mock import AsyncMock, Mock

import pytest

from app.application.dto.responses import FuncionarioResponse, ListarFuncionariosResponse
from app.application.exceptions import ResourceNotFoundException
from app.presentation.api.controllers.funcionario_controller import (
    FuncionarioController,
    FuncionarioControllerFactory,
)
from app.presentation.schemas.funcionario_schemas import (
    FuncionarioListQuerySchema,
    FuncionarioUpdateSchema,
)
from tests.factories import create_valid_create_schema, create_valid_funcionario


def create_service_mock():
    service = Mock()
    service.criar_funcionario = AsyncMock()
    service.buscar_funcionario = AsyncMock()
    service.email_disponivel = AsyncMock(return_value=True)
    service.listar_funcionarios = AsyncMock()
    service.atualizar_funcionario = AsyncMock()
    service.excluir_funcionario = AsyncMock()
    return service


def response_dto():
    return FuncionarioResponse.from_entity(create_valid_funcionario())


@pytest.mark.asyncio
async def test_create_converts_schema_to_request_and_returns_success_schema():
    service = create_service_mock()
    created_response = response_dto()
    service.criar_funcionario.return_value = created_response
    controller = FuncionarioController(Mock(funcionario_service=service))
    create_schema = create_valid_create_schema()

    response = await controller.criar_funcionario(create_schema)

    request = service.criar_funcionario.await_args.args[0]
    assert request.nome_completo == create_schema.nome_completo
    assert request.email == create_schema.email
    assert request.cargo == create_schema.cargo
    assert response.success is True
    assert response.data.email == created_response.email


@pytest.mark.asyncio
async def test_create_propagates_application_error():
    service = create_service_mock()
    error = ResourceNotFoundException("Funcionário", "employee-404")
    service.criar_funcionario.side_effect = error
    controller = FuncionarioController(Mock(funcionario_service=service))

    with pytest.raises(ResourceNotFoundException) as raised:
        await controller.criar_funcionario(create_valid_create_schema())

    assert raised.value is error


@pytest.mark.asyncio
async def test_search_forwards_id_and_converts_response():
    service = create_service_mock()
    service.buscar_funcionario.return_value = response_dto()
    controller = FuncionarioController(Mock(funcionario_service=service))

    response = await controller.buscar_funcionario("employee-123")

    service.buscar_funcionario.assert_awaited_once_with("employee-123")
    assert response.success is True
    assert response.data.id


@pytest.mark.asyncio
async def test_email_availability_delegates_to_service():
    service = create_service_mock()
    service.email_disponivel.return_value = False
    controller = FuncionarioController(Mock(funcionario_service=service))

    assert await controller.email_disponivel("ana@empresa.com") is False
    service.email_disponivel.assert_awaited_once_with("ana@empresa.com")


@pytest.mark.asyncio
async def test_list_converts_entities_and_forwards_pagination_filters():
    service = create_service_mock()
    employee_dto = response_dto()
    service.listar_funcionarios.return_value = ListarFuncionariosResponse(
        funcionarios=[employee_dto], total=7, skip=5, limit=2, has_next=False
    )
    controller = FuncionarioController(Mock(funcionario_service=service))

    response = await controller.listar_funcionarios(
        FuncionarioListQuerySchema(
            skip=5, limit=2, departamento="Tecnologia", cargo="Analista"
        )
    )

    service.listar_funcionarios.assert_awaited_once_with(
        departamento="Tecnologia",
        cargo="Analista",
        ativo=None,
        limite=2,
        offset=5,
    )
    assert response.data.total == 7
    assert response.data.funcionarios[0].id == employee_dto.id


@pytest.mark.asyncio
async def test_list_propagates_application_error():
    service = create_service_mock()
    service.listar_funcionarios.side_effect = ResourceNotFoundException("Filtro")
    controller = FuncionarioController(Mock(funcionario_service=service))

    with pytest.raises(ResourceNotFoundException):
        await controller.listar_funcionarios(FuncionarioListQuerySchema())


@pytest.mark.asyncio
async def test_update_converts_fields_and_uses_empty_string_to_clear_optional_values():
    service = create_service_mock()
    service.atualizar_funcionario.return_value = response_dto()
    controller = FuncionarioController(Mock(funcionario_service=service))

    response = await controller.atualizar_funcionario(
        "employee-123",
        # Explicit nulls are represented as empty strings so the service can unset them.
        FuncionarioUpdateSchema(telefone=None, departamento=None, ativo=True),
    )

    service.atualizar_funcionario.assert_awaited_once_with(
        "employee-123", {"telefone": "", "departamento": "", "ativo": True}
    )
    assert response.success is True


@pytest.mark.asyncio
async def test_update_propagates_application_error():
    service = create_service_mock()
    service.atualizar_funcionario.side_effect = ResourceNotFoundException(
        "Funcionário", "employee-404"
    )
    controller = FuncionarioController(Mock(funcionario_service=service))

    with pytest.raises(ResourceNotFoundException):
        await controller.atualizar_funcionario(
            "employee-404", FuncionarioUpdateSchema(ativo=True)
        )


@pytest.mark.asyncio
async def test_delete_sends_physical_delete_flag_and_returns_confirmation():
    service = create_service_mock()
    controller = FuncionarioController(Mock(funcionario_service=service))

    response = await controller.excluir_funcionario("employee-123")

    service.excluir_funcionario.assert_awaited_once_with("employee-123", False)
    assert response.success is True
    assert response.data["funcionario_id"] == "employee-123"
    assert response.data["excluido_em"]


@pytest.mark.asyncio
async def test_delete_propagates_application_error():
    service = create_service_mock()
    service.excluir_funcionario.side_effect = ResourceNotFoundException(
        "Funcionário", "employee-404"
    )
    controller = FuncionarioController(Mock(funcionario_service=service))

    with pytest.raises(ResourceNotFoundException):
        await controller.excluir_funcionario("employee-404")


@pytest.mark.asyncio
async def test_controller_factory_returns_controller_for_coordinator():
    coordinator = Mock(funcionario_service=create_service_mock())

    controller = await FuncionarioControllerFactory.create_controller(coordinator)

    assert isinstance(controller, FuncionarioController)
    assert controller.coordinator is coordinator
