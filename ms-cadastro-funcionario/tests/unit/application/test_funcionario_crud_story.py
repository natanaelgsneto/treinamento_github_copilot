from datetime import date
from unittest.mock import AsyncMock, MagicMock

import pytest
from pydantic import ValidationError

from app.application.dto.requests import (
    AtualizarFuncionarioRequest,
    CriarFuncionarioRequest,
    ExcluirFuncionarioRequest,
)
from app.application.coordinator import ApplicationCoordinatorFactory
from app.application.exceptions import BusinessRuleException, DuplicateResourceException
from app.application.use_cases.atualizar_funcionario import AtualizarFuncionarioUseCase
from app.application.use_cases.criar_funcionario import CriarFuncionarioUseCase
from app.application.use_cases.excluir_funcionario import ExcluirFuncionarioUseCase
from app.domain.entities.funcionario import Funcionario
from app.infrastructure.database.database_manager import DatabaseManager
from app.presentation.schemas.funcionario_schemas import (
    FuncionarioCreateSchema,
    FuncionarioListQuerySchema,
    FuncionarioUpdateSchema,
)
from app.presentation.api.controllers.funcionario_controller import FuncionarioController
from tests.mocks import FuncionarioRepositoryMock


@pytest.mark.asyncio
async def test_create_normalizes_email_and_rejects_duplicate():
    repository = FuncionarioRepositoryMock()
    use_case = CriarFuncionarioUseCase(repository)
    request = CriarFuncionarioRequest(
        nome_completo="Ana Costa",
        email="ANA@EMPRESA.COM",
        cargo="Analista",
        data_admissao=date(2020, 1, 15),
    )

    created = await use_case.execute(request)

    assert created.email == "ana@empresa.com"
    assert created.data_admissao == request.data_admissao
    with pytest.raises(DuplicateResourceException):
        await use_case.execute(request)


@pytest.mark.asyncio
async def test_update_can_mark_employee_active():
    repository = FuncionarioRepositoryMock()
    funcionario = Funcionario.criar(
        nome_completo="Ana Costa",
        email="ana@empresa.com",
        cargo="Analista",
        data_admissao=date(2020, 1, 15),
    )
    await repository.salvar(funcionario)

    response = await AtualizarFuncionarioUseCase(repository).execute(
        AtualizarFuncionarioRequest(funcionario_id=funcionario.id, ativo=True)
    )

    assert response.ativo is True
    assert (await repository.buscar_por_id(funcionario.id)).ativo is True


@pytest.mark.asyncio
async def test_active_employee_cannot_be_deleted():
    repository = FuncionarioRepositoryMock()
    funcionario = Funcionario.criar(
        nome_completo="Ana Costa",
        email="ana@empresa.com",
        cargo="Analista",
        data_admissao=date(2020, 1, 15),
        ativo=True,
    )
    await repository.salvar(funcionario)

    with pytest.raises(BusinessRuleException):
        await ExcluirFuncionarioUseCase(repository).execute(
            ExcluirFuncionarioRequest(funcionario_id=funcionario.id)
        )

    assert await repository.buscar_por_id(funcionario.id) is not None


def test_email_and_hire_date_are_not_updatable():
    with pytest.raises(ValidationError):
        FuncionarioUpdateSchema(email="new@empresa.com")

    with pytest.raises(ValidationError):
        FuncionarioUpdateSchema(data_admissao="2022-01-01")


def test_create_requires_all_story_fields():
    with pytest.raises(ValidationError):
        FuncionarioCreateSchema(
            nome_completo="Ana Costa",
            email="ana@empresa.com",
            cargo="Analista",
        )


def test_list_filters_are_normalized():
    filters = FuncionarioListQuerySchema(
        departamento=" tecnologia ",
        cargo="analista",
    )

    assert filters.departamento == "Tecnologia"
    assert filters.cargo == "Analista"


@pytest.mark.asyncio
async def test_database_initialization_defines_unique_email_index():
    collection = MagicMock()
    collection.create_indexes = AsyncMock(return_value=["idx_email_unique"])
    collection.list_indexes.return_value.to_list = AsyncMock(
        return_value=[{"name": "idx_email_unique"}]
    )
    database = MagicMock()
    database.__getitem__.return_value = collection

    await DatabaseManager(database).create_indexes()

    index_models = collection.create_indexes.await_args.args[0]
    email_index = next(
        index.document
        for index in index_models
        if "email" in index.document["key"]
    )
    assert email_index["unique"] is True


@pytest.mark.asyncio
async def test_controller_create_and_update_return_story_fields():
    repository = FuncionarioRepositoryMock()
    coordinator = await ApplicationCoordinatorFactory.create(repository)
    controller = FuncionarioController(coordinator)

    created = await controller.criar_funcionario(
        FuncionarioCreateSchema(
            nome_completo="Ana Costa",
            email="ana@gmail.com",
            cargo="Analista",
            data_admissao=date(2020, 1, 15),
            departamento="tecnologia",
        )
    )
    updated = await controller.atualizar_funcionario(
        created.data.id,
        FuncionarioUpdateSchema(ativo=True),
    )

    assert created.data.email == "ana@gmail.com"
    assert created.data.departamento == "Tecnologia"
    assert updated.data.ativo is True
