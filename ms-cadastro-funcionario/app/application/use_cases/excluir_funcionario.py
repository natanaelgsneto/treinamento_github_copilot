"""Caso de uso para excluir funcionários."""

from app.application.dto.requests import ExcluirFuncionarioRequest
from app.application.exceptions import (
    BusinessRuleException,
    ResourceNotFoundException,
    ValidationException,
)
from app.application.use_cases.base import UseCase
from app.domain.exceptions.funcionario_exceptions import (
    FuncionarioAtivoEmProjetosException,
)
from app.domain.repositories.funcionario_repository import (
    AbstractFuncionarioRepository,
)


class ExcluirFuncionarioUseCase(UseCase[ExcluirFuncionarioRequest, bool]):
    """Valida as regras do domínio e remove um funcionário pelo repositório."""

    def __init__(self, funcionario_repository: AbstractFuncionarioRepository) -> None:
        super().__init__()
        self._funcionario_repository = funcionario_repository

    async def execute(self, request: ExcluirFuncionarioRequest) -> bool:
        if (
            not isinstance(request.funcionario_id, str)
            or not request.funcionario_id.strip()
        ):
            raise ValidationException(
                field="funcionario_id",
                rule="é obrigatório",
            )

        funcionario = await self._funcionario_repository.buscar_por_id(
            request.funcionario_id
        )
        if funcionario is None:
            raise ResourceNotFoundException(
                resource="Funcionário",
                identifier=request.funcionario_id,
            )

        try:
            funcionario.validar_exclusao()
        except FuncionarioAtivoEmProjetosException as exc:
            raise BusinessRuleException(
                rule=exc.message,
                context={
                    "funcionario_id": funcionario.id,
                    "nome": funcionario.nome_completo,
                },
            ) from exc

        if not funcionario.id:
            raise ValidationException(
                field="funcionario_id",
                rule="não foi atribuído ao funcionário",
            )

        excluido = await self._funcionario_repository.excluir(funcionario.id)
        if not excluido:
            raise ResourceNotFoundException(
                resource="Funcionário",
                identifier=funcionario.id,
            )
        return True
