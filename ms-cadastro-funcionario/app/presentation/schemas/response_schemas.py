"""
Schemas para respostas padronizadas da API.

Este módulo define os schemas que padronizam as respostas da API,
incluindo respostas de sucesso, erro e validação.
"""

from typing import Any, Dict, List, Optional, Union, TypeVar, Generic
from datetime import datetime, timezone
from pydantic import Field

from .base import BaseSchema

# Type variable para tornar SuccessResponseSchema genérico
T = TypeVar('T')


SUCCESS_DESCRIPTION = "Indica se a operação foi bem-sucedida"

EXAMPLE_RESPONSE_TIMESTAMP = "2024-01-15T10:30:00Z"

DUPLICATE_EMAIL_MESSAGE = "Email já existe no sistema"

ERROR_TIMESTAMP_DESCRIPTION = "Timestamp do erro"

EMPLOYEES_ENDPOINT_PATH = "/api/v1/funcionarios"

EXAMPLE_RESPONSE_EMAIL = "joao.silva@company.com"

EMAIL_FORMAT_ERROR = "Email deve ter formato válido"

class SuccessResponseSchema(BaseSchema, Generic[T]):
    """
    Schema para respostas de sucesso da API.
    
    Padroniza o formato de retorno para operações bem-sucedidas.
    """
    
    success: bool = Field(
        True, 
        description=SUCCESS_DESCRIPTION,
        example=True
    )
    
    message: str = Field(
        ..., 
        description="Mensagem descritiva da operação realizada",
        example="Operação realizada com sucesso"
    )
    
    data: Optional[T] = Field(
        None, 
        description="Dados retornados pela operação",
        example={"id": "123", "nome": "João Silva"}
    )
    
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp da resposta",
        example=EXAMPLE_RESPONSE_TIMESTAMP
    )
    
    class Config:
        """Configuração do schema com exemplos para documentação."""
        json_schema_extra = {
            "examples": [
                {
                    "success": True,
                    "message": "Funcionário criado com sucesso",
                    "data": {
                        "id": "60d5ecb74b24c3b3d8f8e1a2",
                        "nome_completo": "João Silva Santos",
                        "email": "joao.santos@company.com",
                        "cargo": "Desenvolvedor Senior"
                    },
                    "timestamp": EXAMPLE_RESPONSE_TIMESTAMP
                }
            ]
        }


class ErrorResponseSchema(BaseSchema):
    """
    Schema para respostas de erro da API.
    
    Padroniza o formato de retorno para operações que resultaram em erro.
    """
    
    success: bool = Field(
        False, 
        description=SUCCESS_DESCRIPTION,
        example=False
    )
    
    error: str = Field(
        ..., 
        description="Tipo ou código do erro ocorrido",
        example="VALIDATION_ERROR"
    )
    
    message: str = Field(
        ..., 
        description="Mensagem descritiva do erro",
        example="Os dados fornecidos são inválidos"
    )
    
    details: Optional[Dict[str, Any]] = Field(
        None, 
        description="Detalhes adicionais sobre o erro",
        example={"field": "email", "reason": DUPLICATE_EMAIL_MESSAGE}
    )
    
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description=ERROR_TIMESTAMP_DESCRIPTION,
        example=EXAMPLE_RESPONSE_TIMESTAMP
    )
    
    path: Optional[str] = Field(
        None,
        description="Caminho da API onde o erro ocorreu",
        example=EMPLOYEES_ENDPOINT_PATH
    )
    
    class Config:
        """Configuração do schema com exemplos para documentação."""
        json_schema_extra = {
            "examples": [
                {
                    "success": False,
                    "error": "DUPLICATE_EMAIL",
                    "message": DUPLICATE_EMAIL_MESSAGE,
                    "details": {
                        "email": EXAMPLE_RESPONSE_EMAIL,
                        "field": "email"
                    },
                    "timestamp": EXAMPLE_RESPONSE_TIMESTAMP,
                    "path": EMPLOYEES_ENDPOINT_PATH
                }
            ]
        }


class ValidationErrorDetailSchema(BaseSchema):
    """
    Schema para detalhes de erro de validação individual.
    """
    
    field: str = Field(
        ..., 
        description="Campo que contém o erro de validação",
        example="email"
    )
    
    message: str = Field(
        ..., 
        description="Mensagem específica do erro de validação",
        example=EMAIL_FORMAT_ERROR
    )
    
    value: Optional[Any] = Field(
        None, 
        description="Valor que causou o erro (pode ser omitido por segurança)",
        example="invalid-email"
    )
    
    code: Optional[str] = Field(
        None,
        description="Código específico do erro de validação",
        example="INVALID_FORMAT"
    )


class ValidationErrorSchema(BaseSchema):
    """
    Schema para respostas de erro de validação.
    
    Especialização do ErrorResponseSchema para erros de validação,
    fornecendo detalhes específicos sobre cada campo com erro.
    """
    
    success: bool = Field(
        False, 
        description=SUCCESS_DESCRIPTION,
        example=False
    )
    
    error: str = Field(
        "VALIDATION_ERROR", 
        description="Tipo do erro (sempre VALIDATION_ERROR para este schema)",
        example="VALIDATION_ERROR"
    )
    
    message: str = Field(
        ..., 
        description="Mensagem geral sobre os erros de validação",
        example="Foram encontrados erros de validação nos dados fornecidos"
    )
    
    errors: List[ValidationErrorDetailSchema] = Field(
        ..., 
        description="Lista detalhada de erros de validação por campo",
        example=[
            {
                "field": "email",
                "message": EMAIL_FORMAT_ERROR,
                "value": "invalid-email",
                "code": "INVALID_FORMAT"
            }
        ]
    )
    
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description=ERROR_TIMESTAMP_DESCRIPTION,
        example=EXAMPLE_RESPONSE_TIMESTAMP
    )
    
    path: Optional[str] = Field(
        None,
        description="Caminho da API onde o erro ocorreu",
        example=EMPLOYEES_ENDPOINT_PATH
    )
    
    class Config:
        """Configuração do schema com exemplos para documentação."""
        json_schema_extra = {
            "examples": [
                {
                    "success": False,
                    "error": "VALIDATION_ERROR",
                    "message": "Foram encontrados erros de validação nos dados fornecidos",
                    "errors": [
                        {
                            "field": "email",
                            "message": EMAIL_FORMAT_ERROR,
                            "value": "invalid-email",
                            "code": "INVALID_FORMAT"
                        },
                        {
                            "field": "nome_completo",
                            "message": "Nome deve conter pelo menos 2 palavras",
                            "code": "INVALID_LENGTH"
                        }
                    ],
                    "timestamp": EXAMPLE_RESPONSE_TIMESTAMP,
                    "path": EMPLOYEES_ENDPOINT_PATH
                }
            ]
        }


class NotFoundErrorSchema(BaseSchema):
    """
    Schema específico para erros 404 - Recurso não encontrado.
    """
    
    success: bool = Field(
        False, 
        description=SUCCESS_DESCRIPTION,
        example=False
    )
    
    error: str = Field(
        "NOT_FOUND", 
        description="Tipo do erro (sempre NOT_FOUND para este schema)",
        example="NOT_FOUND"
    )
    
    message: str = Field(
        ..., 
        description="Mensagem descritiva do recurso não encontrado",
        example="Funcionário não encontrado"
    )
    
    resource: str = Field(
        ...,
        description="Tipo do recurso que não foi encontrado",
        example="funcionario"
    )
    
    identifier: Optional[str] = Field(
        None,
        description="Identificador do recurso que não foi encontrado",
        example="60d5ecb74b24c3b3d8f8e1a2"
    )
    
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description=ERROR_TIMESTAMP_DESCRIPTION,
        example=EXAMPLE_RESPONSE_TIMESTAMP
    )
    
    class Config:
        """Configuração do schema com exemplos para documentação."""
        json_schema_extra = {
            "examples": [
                {
                    "success": False,
                    "error": "NOT_FOUND",
                    "message": "Funcionário não encontrado",
                    "resource": "funcionario",
                    "identifier": "60d5ecb74b24c3b3d8f8e1a2",
                    "timestamp": EXAMPLE_RESPONSE_TIMESTAMP
                }
            ]
        }


class ConflictErrorSchema(BaseSchema):
    """
    Schema específico para erros 409 - Conflito (ex: email duplicado).
    """
    
    success: bool = Field(
        False, 
        description=SUCCESS_DESCRIPTION,
        example=False
    )
    
    error: str = Field(
        "CONFLICT", 
        description="Tipo do erro (sempre CONFLICT para este schema)",
        example="CONFLICT"
    )
    
    message: str = Field(
        ..., 
        description="Mensagem descritiva do conflito",
        example=DUPLICATE_EMAIL_MESSAGE
    )
    
    conflict_field: str = Field(
        ...,
        description="Campo que causou o conflito",
        example="email"
    )
    
    conflict_value: Optional[str] = Field(
        None,
        description="Valor que causou o conflito",
        example=EXAMPLE_RESPONSE_EMAIL
    )
    
    timestamp: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description=ERROR_TIMESTAMP_DESCRIPTION,
        example=EXAMPLE_RESPONSE_TIMESTAMP
    )
    
    class Config:
        """Configuração do schema com exemplos para documentação."""
        json_schema_extra = {
            "examples": [
                {
                    "success": False,
                    "error": "CONFLICT",
                    "message": DUPLICATE_EMAIL_MESSAGE,
                    "conflict_field": "email",
                    "conflict_value": EXAMPLE_RESPONSE_EMAIL,
                    "timestamp": EXAMPLE_RESPONSE_TIMESTAMP
                }
            ]
        }


# Schemas de resposta para diferentes códigos HTTP
class ResponseSchemas:
    """
    Classe com mapeamentos de schemas para diferentes códigos de status HTTP.
    
    Facilita a documentação da API indicando qual schema usar para cada status.
    """
    
    # Respostas de sucesso
    SUCCESS = SuccessResponseSchema
    
    # Respostas de erro cliente (4xx)
    BAD_REQUEST = ValidationErrorSchema
    NOT_FOUND = NotFoundErrorSchema
    CONFLICT = ConflictErrorSchema
    VALIDATION_ERROR = ValidationErrorSchema
    
    # Respostas de erro servidor (5xx)
    INTERNAL_ERROR = ErrorResponseSchema
    
    @classmethod
    def get_responses_dict(cls, success_schema: Any = None) -> Dict[Union[int, str], Dict[str, Any]]:
        """
        Retorna dicionário de respostas para usar na documentação do FastAPI.
        
        Args:
            success_schema: Schema específico para resposta de sucesso (200)
            
        Returns:
            Dicionário com códigos de status e seus schemas correspondentes
        """
        responses = {
            200: {
                "model": success_schema or cls.SUCCESS,
                "description": "Operação realizada com sucesso"
            },
            400: {
                "model": cls.BAD_REQUEST,
                "description": "Dados de entrada inválidos"
            },
            404: {
                "model": cls.NOT_FOUND,
                "description": "Recurso não encontrado"
            },
            409: {
                "model": cls.CONFLICT,
                "description": "Conflito - recurso já existe"
            },
            422: {
                "model": cls.VALIDATION_ERROR,
                "description": "Erro de validação"
            },
            500: {
                "model": cls.INTERNAL_ERROR,
                "description": "Erro interno do servidor"
            }
        }
        
        return responses