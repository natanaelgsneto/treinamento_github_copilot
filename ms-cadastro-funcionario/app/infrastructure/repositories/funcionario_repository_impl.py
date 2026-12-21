"""Repositório assíncrono de funcionários implementado sobre MongoDB."""

import logging
from datetime import datetime, timezone
from typing import Dict, List, NoReturn, Optional

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorCollection
from pymongo.errors import DuplicateKeyError, PyMongoError, WriteError

from app.domain.entities.funcionario import Funcionario
from app.domain.exceptions.funcionario_exceptions import (
    DadosInvalidosException,
    EmailDuplicadoException,
    ErroOperacaoException,
    FuncionarioNaoEncontradoException,
)
from app.domain.repositories.funcionario_repository import (
    AbstractFuncionarioRepository,
)
from app.infrastructure.database.models import FuncionarioModel

INVALID_EMPLOYEE_ID_MESSAGE = "ID do funcionário inválido"

logger = logging.getLogger(__name__)


class FuncionarioRepositoryImpl(AbstractFuncionarioRepository):
    """Implementação do contrato de funcionários usando uma coleção MongoDB."""

    def __init__(self, collection: AsyncIOMotorCollection) -> None:
        self.collection = collection

    async def salvar(self, funcionario: Funcionario) -> Funcionario:
        document = FuncionarioModel.from_entity(funcionario)
        document.pop("_id", None)

        try:
            result = await self.collection.insert_one(document)
        except DuplicateKeyError as exc:
            raise EmailDuplicadoException(funcionario.email.value) from exc
        except WriteError as exc:
            raise DadosInvalidosException(
                "funcionario",
                funcionario.email.value,
                f"Documento rejeitado pelo MongoDB: {exc}",
            ) from exc
        except PyMongoError as exc:
            self._raise_operation_error("salvar funcionário", exc)

        funcionario.id = str(result.inserted_id)
        return funcionario

    async def buscar_por_id(self, funcionario_id: str) -> Optional[Funcionario]:
        if not ObjectId.is_valid(funcionario_id):
            return None

        try:
            document = await self.collection.find_one(
                {"_id": ObjectId(funcionario_id)}
            )
        except PyMongoError as exc:
            self._raise_operation_error("buscar funcionário por ID", exc)

        return FuncionarioModel.to_entity(document) if document else None

    async def buscar_por_email(self, email: str) -> Optional[Funcionario]:
        try:
            document = await self.collection.find_one({"email": email})
        except PyMongoError as exc:
            self._raise_operation_error("buscar funcionário por email", exc)

        return FuncionarioModel.to_entity(document) if document else None

    async def listar_todos(
        self,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Funcionario]:
        return await self.listar_por_filtros(skip=skip, limit=limit)

    async def listar_por_filtros(
        self,
        departamento: Optional[str] = None,
        cargo: Optional[str] = None,
        ativo: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Funcionario]:
        self._validate_pagination(skip, limit)
        query = self._build_filters(departamento, cargo, ativo)

        try:
            cursor = (
                self.collection.find(query)
                .sort("created_at", -1)
                .skip(skip)
                .limit(limit)
            )
            documents = await cursor.to_list(length=limit)
        except PyMongoError as exc:
            self._raise_operation_error("listar funcionários", exc)

        return [FuncionarioModel.to_entity(document) for document in documents]

    async def contar_total(self) -> int:
        try:
            return await self.collection.count_documents({})
        except PyMongoError as exc:
            self._raise_operation_error("contar funcionários", exc)

    async def contar_por_filtros(
        self,
        departamento: Optional[str] = None,
        cargo: Optional[str] = None,
        ativo: Optional[bool] = None,
    ) -> int:
        query = self._build_filters(departamento, cargo, ativo)
        try:
            return await self.collection.count_documents(query)
        except PyMongoError as exc:
            self._raise_operation_error("contar funcionários filtrados", exc)

    async def atualizar(self, funcionario: Funcionario) -> Funcionario:
        if not funcionario.id:
            raise DadosInvalidosException(
                "id",
                "None",
                "ID do funcionário é obrigatório para atualização",
            )
        if not ObjectId.is_valid(funcionario.id):
            raise DadosInvalidosException(
                "id",
                funcionario.id,
                INVALID_EMPLOYEE_ID_MESSAGE,
            )

        funcionario.updated_at = datetime.now(timezone.utc)
        update_document = FuncionarioModel.to_update_document(
            funcionario,
            campos_permitidos=[
                "nome_completo",
                "cargo",
                "telefone",
                "departamento",
                "salario",
                "ativo",
                "updated_at",
            ],
        )
        try:
            result = await self.collection.update_one(
                {"_id": ObjectId(funcionario.id)},
                update_document,
            )
        except PyMongoError as exc:
            self._raise_operation_error("atualizar funcionário", exc)

        matched_count = getattr(result, "matched_count", None)
        modified_count = getattr(result, "modified_count", None)
        not_found = (
            isinstance(matched_count, int) and matched_count == 0
        ) or (
            not isinstance(matched_count, int)
            and isinstance(modified_count, int)
            and modified_count == 0
        )
        if not_found:
            raise FuncionarioNaoEncontradoException(funcionario.id)
        return funcionario

    async def excluir(self, funcionario_id: str) -> bool:
        if not ObjectId.is_valid(funcionario_id):
            raise DadosInvalidosException(
                "id",
                funcionario_id,
                INVALID_EMPLOYEE_ID_MESSAGE,
            )

        try:
            result = await self.collection.delete_one(
                {"_id": ObjectId(funcionario_id)}
            )
        except PyMongoError as exc:
            self._raise_operation_error("excluir funcionário", exc)

        return result.deleted_count > 0

    async def verificar_email_existe(
        self,
        email: str,
        excluir_id: Optional[str] = None,
    ) -> bool:
        query: Dict[str, object] = {"email": email}
        if excluir_id is not None:
            if not ObjectId.is_valid(excluir_id):
                raise DadosInvalidosException(
                    "id",
                    excluir_id,
                    INVALID_EMPLOYEE_ID_MESSAGE,
                )
            query["_id"] = {"$ne": ObjectId(excluir_id)}

        try:
            return await self.collection.count_documents(query) > 0
        except PyMongoError as exc:
            self._raise_operation_error("verificar email", exc)

    @staticmethod
    def _build_filters(
        departamento: Optional[str],
        cargo: Optional[str],
        ativo: Optional[bool],
    ) -> Dict[str, object]:
        query: Dict[str, object] = {}
        if departamento:
            query["departamento"] = departamento
        if cargo:
            query["cargo"] = cargo
        if ativo is not None:
            query["ativo"] = ativo
        return query

    @staticmethod
    def _validate_pagination(skip: int, limit: int) -> None:
        if skip < 0:
            raise DadosInvalidosException(
                "skip",
                str(skip),
                "O deslocamento da paginação não pode ser negativo",
            )
        if limit < 1:
            raise DadosInvalidosException(
                "limit",
                str(limit),
                "O limite da paginação deve ser maior que zero",
            )

    @staticmethod
    def _raise_operation_error(operation: str, cause: PyMongoError) -> NoReturn:
        logger.error("Falha na operação MongoDB '%s': %s", operation, cause)
        raise ErroOperacaoException(str(cause), operation) from cause