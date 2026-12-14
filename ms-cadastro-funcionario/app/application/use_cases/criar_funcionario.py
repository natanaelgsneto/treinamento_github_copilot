"""Caso de uso para cadastrar funcionários."""

from app.application.dto.requests import CriarFuncionarioRequest
from app.application.dto.responses import FuncionarioResponse
from app.application.exceptions import DuplicateResourceException, ValidationException
from app.application.use_cases.base import UseCase
from app.domain.entities.funcionario import Funcionario
from app.domain.exceptions.funcionario_exceptions import (
    DadosInvalidosException,
    EmailDuplicadoException,
)
from app.domain.repositories.funcionario_repository import AbstractFuncionarioRepository


class CriarFuncionarioUseCase(UseCase[CriarFuncionarioRequest, FuncionarioResponse]):
    """Valida e persiste um novo funcionário."""

    def __init__(self, funcionario_repository: AbstractFuncionarioRepository):
        super().__init__()
        self._funcionario_repository = funcionario_repository

    async def execute(self, request: CriarFuncionarioRequest) -> FuncionarioResponse:
        try:
            funcionario = Funcionario.criar(
                nome_completo=request.nome_completo,
                email=request.email,
                cargo=request.cargo,
                data_admissao=request.data_admissao,
                telefone=request.telefone,
                departamento=request.departamento,
                salario=request.salario,
                ativo=request.ativo,
            )
        except DadosInvalidosException as exc:
            raise ValidationException(
                field=exc.campo,
                value=exc.valor,
                rule=exc.regra or exc.message,
            ) from exc

        if await self._funcionario_repository.buscar_por_email(funcionario.email.value):
            raise DuplicateResourceException(
                resource="Funcionário",
                field="email",
                value=funcionario.email.value,
            )

        try:
            funcionario_criado = await self._funcionario_repository.salvar(funcionario)
        except EmailDuplicadoException as exc:
            raise DuplicateResourceException(
                resource="Funcionário",
                field="email",
                value=funcionario.email.value,
            ) from exc

        return FuncionarioResponse.from_entity(funcionario_criado)
