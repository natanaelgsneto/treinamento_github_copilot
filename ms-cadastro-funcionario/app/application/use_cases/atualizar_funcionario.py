"""Caso de uso para atualizar dados mutáveis de um funcionário."""

from app.application.dto.requests import AtualizarFuncionarioRequest
from app.application.dto.responses import FuncionarioResponse
from app.application.exceptions import ResourceNotFoundException, ValidationException
from app.application.use_cases.base import UseCase
from app.domain.entities.funcionario import Funcionario
from app.domain.exceptions.funcionario_exceptions import (
    DadosInvalidosException,
    FuncionarioNaoEncontradoException,
)
from app.domain.repositories.funcionario_repository import AbstractFuncionarioRepository


class AtualizarFuncionarioUseCase(UseCase[AtualizarFuncionarioRequest, FuncionarioResponse]):
    """Atualiza funcionário sem permitir alteração de email ou admissão."""

    def __init__(self, funcionario_repository: AbstractFuncionarioRepository):
        super().__init__()
        self._funcionario_repository = funcionario_repository

    async def execute(self, request: AtualizarFuncionarioRequest) -> FuncionarioResponse:
        self._validate_request(request)

        funcionario = await self._funcionario_repository.buscar_por_id(request.funcionario_id)
        if funcionario is None:
            raise ResourceNotFoundException(
                resource="Funcionário",
                identifier=request.funcionario_id,
            )

        try:
            funcionario.atualizar(
                email=request.email,
                data_admissao=request.data_admissao,
                nome_completo=request.nome_completo,
                cargo=request.cargo,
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

        try:
            salvo = await self._funcionario_repository.atualizar(funcionario)
        except FuncionarioNaoEncontradoException as exc:
            raise ResourceNotFoundException(
                resource="Funcionário",
                identifier=request.funcionario_id,
            ) from exc
        return FuncionarioResponse.from_entity(salvo)

    @staticmethod
    def _validate_request(request: AtualizarFuncionarioRequest) -> None:
        if (
            not isinstance(request.funcionario_id, str)
            or not request.funcionario_id.strip()
        ):
            raise ValidationException(field="funcionario_id", rule="é obrigatório")

        campos = (
            request.email,
            request.data_admissao,
            request.nome_completo,
            request.telefone,
            request.cargo,
            request.departamento,
            request.salario,
            request.ativo,
        )
        if all(campo is None for campo in campos):
            raise ValidationException(
                field="dados_atualizacao",
                rule="pelo menos um campo deve ser fornecido para atualização",
            )
