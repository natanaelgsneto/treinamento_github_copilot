from datetime import date, datetime, timezone
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.application.exceptions import (
    BusinessRuleException,
    DuplicateResourceException,
    ResourceNotFoundException,
    ValidationException,
)
from app.presentation.api.dependencies.dependencies import get_funcionario_controller
from app.presentation.api.v1 import api_router
from app.presentation.schemas.funcionario_schemas import (
    FuncionarioListResponseSchema,
    FuncionarioResponseSchema,
)
from app.presentation.schemas.response_schemas import SuccessResponseSchema


EMPLOYEE_ID = "507f1f77bcf86cd799439011"


def create_controller_mock():
    controller = Mock()
    controller.criar_funcionario = AsyncMock()
    controller.listar_funcionarios = AsyncMock()
    controller.buscar_funcionario = AsyncMock()
    controller.atualizar_funcionario = AsyncMock()
    controller.excluir_funcionario = AsyncMock()
    controller.email_disponivel = AsyncMock(return_value=True)
    return controller


def create_client(controller):
    app = FastAPI()
    app.include_router(api_router)
    app.dependency_overrides[get_funcionario_controller] = lambda: controller
    return TestClient(app), app


def employee_success_response():
    employee = FuncionarioResponseSchema(
        id=EMPLOYEE_ID,
        nome_completo="Ana Costa",
        email="ana@empresa.com",
        cargo="Analista",
        data_admissao=date(2023, 1, 15),
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    return SuccessResponseSchema[FuncionarioResponseSchema](
        message="Funcionário encontrado", data=employee
    )


def list_success_response():
    listing = FuncionarioListResponseSchema(
        funcionarios=[], total=0, skip=0, limit=10, has_next=False
    )
    return SuccessResponseSchema[FuncionarioListResponseSchema](
        message="0 funcionários encontrados", data=listing
    )


def employee_payload():
    return {
        "nome_completo": "Ana Costa",
        "email": "ana@empresa.com",
        "cargo": "Analista",
        "data_admissao": "2023-01-15",
    }


def test_create_employee_returns_created_response_and_calls_controller():
    controller = create_controller_mock()
    controller.criar_funcionario.return_value = employee_success_response()
    client, app = create_client(controller)

    try:
        response = client.post("/api/v1/funcionarios", json=employee_payload())
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 201
    assert response.json()["success"] is True
    controller.criar_funcionario.assert_awaited_once()


@pytest.mark.parametrize(
    ("exception", "status_code", "error_code"),
    [
        (
            DuplicateResourceException("Funcionário", "email", "ana@empresa.com"),
            409,
            "DUPLICATE_EMAIL",
        ),
        (ValidationException("email", "inválido", "formato"), 422, "VALIDATION_ERROR"),
        (BusinessRuleException("operação bloqueada"), 400, "BUSINESS_RULE_ERROR"),
    ],
)
def test_create_employee_maps_application_errors(exception, status_code, error_code):
    controller = create_controller_mock()
    controller.criar_funcionario.side_effect = exception
    client, app = create_client(controller)

    try:
        response = client.post("/api/v1/funcionarios", json=employee_payload())
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == status_code
    assert response.json()["detail"]["error"] == error_code


def test_list_employees_forwards_canonical_pagination_and_filters():
    controller = create_controller_mock()
    controller.listar_funcionarios.return_value = list_success_response()
    client, app = create_client(controller)

    try:
        response = client.get(
            "/api/v1/funcionarios?skip=20&limit=5&departamento=Tecnologia&cargo=Analista"
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    query = controller.listar_funcionarios.await_args.args[0]
    assert query.skip == 20
    assert query.limit == 5
    assert query.departamento == "Tecnologia"
    assert query.cargo == "Analista"


def test_list_employees_accepts_legacy_page_and_size():
    controller = create_controller_mock()
    controller.listar_funcionarios.return_value = list_success_response()
    client, app = create_client(controller)

    try:
        response = client.get("/api/v1/funcionarios?page=3&size=4")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    query = controller.listar_funcionarios.await_args.args[0]
    assert query.skip == 8
    assert query.limit == 4


@pytest.mark.parametrize("query", ["skip=-1", "limit=0", "limit=101"])
def test_list_employees_rejects_invalid_pagination_before_controller(query):
    controller = create_controller_mock()
    client, app = create_client(controller)

    try:
        response = client.get(f"/api/v1/funcionarios?{query}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422
    controller.listar_funcionarios.assert_not_awaited()


def test_get_employee_rejects_invalid_object_id():
    controller = create_controller_mock()
    client, app = create_client(controller)

    try:
        response = client.get("/api/v1/funcionarios/not-an-object-id")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 400
    assert response.json()["detail"]["error"] == "INVALID_ID"
    controller.buscar_funcionario.assert_not_awaited()


def test_get_employee_maps_missing_resource_to_404():
    controller = create_controller_mock()
    controller.buscar_funcionario.side_effect = ResourceNotFoundException(
        "Funcionário", EMPLOYEE_ID
    )
    client, app = create_client(controller)

    try:
        response = client.get(f"/api/v1/funcionarios/{EMPLOYEE_ID}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 404
    assert response.json()["detail"]["funcionario_id"] == EMPLOYEE_ID


@pytest.mark.parametrize(
    ("exception", "status_code", "error_code"),
    [
        (ResourceNotFoundException("Funcionário", EMPLOYEE_ID), 404, "FUNCIONARIO_NOT_FOUND"),
        (ValidationException("salario", "-1", "positivo"), 422, "VALIDATION_ERROR"),
        (BusinessRuleException("atualização bloqueada"), 400, "BUSINESS_RULE_ERROR"),
    ],
)
def test_update_employee_maps_application_errors(exception, status_code, error_code):
    controller = create_controller_mock()
    controller.atualizar_funcionario.side_effect = exception
    client, app = create_client(controller)

    try:
        response = client.put(
            f"/api/v1/funcionarios/{EMPLOYEE_ID}", json={"ativo": True}
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == status_code
    assert response.json()["detail"]["error"] == error_code


def test_delete_employee_returns_no_content():
    controller = create_controller_mock()
    client, app = create_client(controller)

    try:
        response = client.delete(f"/api/v1/funcionarios/{EMPLOYEE_ID}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 204
    controller.excluir_funcionario.assert_awaited_once_with(EMPLOYEE_ID)


@pytest.mark.parametrize(
    ("exception", "status_code", "error_code"),
    [
        (ResourceNotFoundException("Funcionário", EMPLOYEE_ID), 404, "FUNCIONARIO_NOT_FOUND"),
        (BusinessRuleException("funcionário ativo"), 409, "DELETION_NOT_ALLOWED"),
    ],
)
def test_delete_employee_maps_application_errors(exception, status_code, error_code):
    controller = create_controller_mock()
    controller.excluir_funcionario.side_effect = exception
    client, app = create_client(controller)

    try:
        response = client.delete(f"/api/v1/funcionarios/{EMPLOYEE_ID}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == status_code
    assert response.json()["detail"]["error"] == error_code


@pytest.mark.parametrize("available", [True, False])
def test_email_validation_returns_controller_availability(available):
    controller = create_controller_mock()
    controller.email_disponivel.return_value = available
    client, app = create_client(controller)

    try:
        response = client.post(
            "/api/v1/funcionarios/validar/email?email=ana%40empresa.com"
        )
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["disponivel"] is available
    controller.email_disponivel.assert_awaited_once_with("ana@empresa.com")


def test_email_validation_rejects_malformed_email():
    controller = create_controller_mock()
    client, app = create_client(controller)

    try:
        response = client.post("/api/v1/funcionarios/validar/email?email=bad-email")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 422
    controller.email_disponivel.assert_not_awaited()


@pytest.mark.parametrize(
    ("cpf", "expected"), [("52998224725", True), ("11111111111", False)]
)
def test_cpf_validation_reports_result(cpf, expected):
    controller = create_controller_mock()
    client, app = create_client(controller)

    try:
        response = client.post(f"/api/v1/funcionarios/validar/cpf?cpf={cpf}")
    finally:
        app.dependency_overrides.clear()

    assert response.status_code == 200
    assert response.json()["valido"] is expected
