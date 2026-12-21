from decimal import Decimal
from unittest.mock import AsyncMock, Mock

import pytest

from app.application.dto.requests import AtualizarFuncionarioRequest, ExcluirFuncionarioRequest
from app.application.exceptions import (
    BusinessRuleException,
    ResourceNotFoundException,
    ValidationException,
)
from app.application.use_cases.atualizar_funcionario import AtualizarFuncionarioUseCase
from app.application.use_cases.excluir_funcionario import ExcluirFuncionarioUseCase
from app.domain.exceptions.funcionario_exceptions import (
    FuncionarioNaoEncontradoException,
)
from tests.factories import create_valid_funcionario


def repository_mock():
    repository = Mock()
    repository.buscar_por_id = AsyncMock(return_value=None)
    repository.atualizar = AsyncMock()
    repository.excluir = AsyncMock(return_value=True)
    return repository


@pytest.mark.asyncio
async def test_atualizar_rejeita_requisicao_sem_campos_mutaveis():
    repository = repository_mock()

    with pytest.raises(ValidationException) as error:
        await AtualizarFuncionarioUseCase(repository).execute(
            AtualizarFuncionarioRequest(funcionario_id="employee-123")
        )

    assert error.value.details["field"] == "dados_atualizacao"
    repository.buscar_por_id.assert_not_awaited()


@pytest.mark.asyncio
async def test_atualizar_funcionario_ausente_gera_resource_not_found():
    repository = repository_mock()

    with pytest.raises(ResourceNotFoundException):
        await AtualizarFuncionarioUseCase(repository).execute(
            AtualizarFuncionarioRequest(funcionario_id="employee-123", ativo=True)
        )

    repository.buscar_por_id.assert_awaited_once_with("employee-123")
    repository.atualizar.assert_not_awaited()


@pytest.mark.asyncio
async def test_atualizar_converte_dados_de_dominio_invalidos_em_validation_exception():
    repository = repository_mock()
    funcionario = create_valid_funcionario()
    repository.buscar_por_id.return_value = funcionario

    with pytest.raises(ValidationException) as error:
        await AtualizarFuncionarioUseCase(repository).execute(
            AtualizarFuncionarioRequest(
                funcionario_id=funcionario.id, salario=Decimal("-10.00")
            )
        )

    assert error.value.details["field"] == "salario"
    repository.atualizar.assert_not_awaited()


@pytest.mark.asyncio
async def test_atualizar_mapeia_funcionario_removido_antes_do_update():
    repository = repository_mock()
    funcionario = create_valid_funcionario()
    repository.buscar_por_id.return_value = funcionario
    repository.atualizar.side_effect = FuncionarioNaoEncontradoException(
        funcionario_id=funcionario.id
    )

    with pytest.raises(ResourceNotFoundException) as error:
        await AtualizarFuncionarioUseCase(repository).execute(
            AtualizarFuncionarioRequest(funcionario_id=funcionario.id, ativo=True)
        )

    assert error.value.details["identifier"] == funcionario.id
    repository.atualizar.assert_awaited_once_with(funcionario)


@pytest.mark.asyncio
async def test_excluir_funcionario_ausente_gera_resource_not_found():
    repository = repository_mock()

    with pytest.raises(ResourceNotFoundException):
        await ExcluirFuncionarioUseCase(repository).execute(
            ExcluirFuncionarioRequest(funcionario_id="employee-404")
        )

    repository.buscar_por_id.assert_awaited_once_with("employee-404")
    repository.excluir.assert_not_awaited()


@pytest.mark.asyncio
async def test_excluir_mapeia_bloqueio_de_exclusao_do_dominio():
    repository = repository_mock()
    funcionario = create_valid_funcionario(ativo=True)
    repository.buscar_por_id.return_value = funcionario

    with pytest.raises(BusinessRuleException) as error:
        await ExcluirFuncionarioUseCase(repository).execute(
            ExcluirFuncionarioRequest(funcionario_id=funcionario.id)
        )

    assert error.value.details["funcionario_id"] == funcionario.id
    repository.excluir.assert_not_awaited()


@pytest.mark.asyncio
async def test_excluir_rejeita_entidade_sem_id_persistido():
    repository = repository_mock()
    funcionario = create_valid_funcionario(id=None)
    repository.buscar_por_id.return_value = funcionario

    with pytest.raises(ValidationException) as error:
        await ExcluirFuncionarioUseCase(repository).execute(
            ExcluirFuncionarioRequest(funcionario_id="temporary-id")
        )

    assert error.value.details["field"] == "funcionario_id"
    repository.excluir.assert_not_awaited()


@pytest.mark.asyncio
async def test_excluir_rejeita_resultado_sem_documento_removido():
    repository = repository_mock()
    funcionario = create_valid_funcionario()
    repository.buscar_por_id.return_value = funcionario
    repository.excluir.return_value = False

    with pytest.raises(ResourceNotFoundException):
        await ExcluirFuncionarioUseCase(repository).execute(
            ExcluirFuncionarioRequest(funcionario_id=funcionario.id)
        )

    repository.excluir.assert_awaited_once_with(funcionario.id)
