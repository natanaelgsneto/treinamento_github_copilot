"""
Schemas Pydantic para operações relacionadas a funcionários.

Este módulo contém todos os schemas de entrada, saída e validação
para as operações CRUD de funcionários.
"""

from datetime import date, datetime, timezone
from typing import Any, List, Optional
from pydantic import ConfigDict, Field, field_validator, model_validator
from decimal import Decimal

from .base import BaseSchema, TimestampMixin, PaginationMixin
from .validators import CustomValidators


EXAMPLE_EMPLOYEE_NAME = "João Silva Santos"

EXAMPLE_EMPLOYEE_EMAIL = "joao.santos@company.com"

EMPLOYEE_ROLE_DESCRIPTION = "Cargo do funcionário"

EXAMPLE_EMPLOYEE_ROLE = "Desenvolvedor Senior"

EXAMPLE_EMPLOYEE_PHONE = "(11) 99999-9999"

EMPLOYEE_SALARY_DESCRIPTION = "Salário do funcionário"

EXAMPLE_EMPLOYEE_TIMESTAMP = "2024-01-15T10:00:00Z"

class FuncionarioCreateSchema(BaseSchema):
    """
    Schema para criação de funcionário.
    
    Contém todos os campos necessários e opcionais para criar um novo funcionário,
    com validações apropriadas para cada campo.
    """
    
    nome_completo: str = Field(
        ...,
        max_length=100,
        description="Nome completo do funcionário (mínimo 2 palavras)",
        examples=[EXAMPLE_EMPLOYEE_NAME]
    )
    
    email: str = Field(
        ...,
        max_length=254,
        description="Email único do funcionário",
        examples=[EXAMPLE_EMPLOYEE_EMAIL],
        json_schema_extra={"format": "email"},
    )
    
    cargo: str = Field(
        ...,
        max_length=50,
        description=EMPLOYEE_ROLE_DESCRIPTION,
        examples=[EXAMPLE_EMPLOYEE_ROLE]
    )
    
    data_admissao: date = Field(
        ...,
        description="Data de admissão do funcionário",
        examples=["2023-01-15"]
    )
    
    telefone: Optional[str] = Field(
        None,
        max_length=20,
        description="Telefone no formato brasileiro",
        examples=[EXAMPLE_EMPLOYEE_PHONE]
    )
    
    departamento: Optional[str] = Field(
        None,
        max_length=50,
        description="Departamento do funcionário",
        examples=["Tecnologia"]
    )
    
    salario: Optional[Decimal] = Field(
        None,
        description=EMPLOYEE_SALARY_DESCRIPTION,
        examples=[5000.00]
    )

    ativo: bool = Field(
        False,
        description="Indica se o funcionário está ativo em projetos"
    )
    
    # Validadores customizados
    @field_validator('nome_completo')
    @classmethod
    def validar_nome_completo(cls, v: str) -> str:
        """Valida e normaliza nome completo."""
        return CustomValidators.validar_nome_completo(v)
    
    @field_validator('telefone')
    @classmethod
    def validar_telefone(cls, v: Optional[str]) -> Optional[str]:
        """Valida formato de telefone brasileiro."""
        return CustomValidators.validar_telefone_brasileiro(v)
    
    @field_validator('email')
    @classmethod
    def validar_email(cls, v: str) -> str:
        """Valida e normaliza email usando o value object do domínio."""
        return CustomValidators.normalizar_email(v)
    
    @field_validator('cargo')
    @classmethod
    def validar_cargo(cls, v: str) -> str:
        """Valida e normaliza cargo."""
        return CustomValidators.normalizar_cargo(v)
    
    @field_validator('departamento')
    @classmethod
    def validar_departamento(cls, v: Optional[str]) -> Optional[str]:
        """Valida e normaliza departamento."""
        return CustomValidators.normalizar_departamento(v)
    
    @field_validator('data_admissao')
    @classmethod
    def validar_data_admissao(cls, v: date) -> date:
        """Valida data de admissão."""
        return CustomValidators.validar_data_admissao(v)
    
    @field_validator('salario')
    @classmethod
    def validar_salario(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Valida salário."""
        if v is None:
            return None
        return CustomValidators.validar_salario(v)
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "nome_completo": EXAMPLE_EMPLOYEE_NAME,
                "email": EXAMPLE_EMPLOYEE_EMAIL,
                "cargo": EXAMPLE_EMPLOYEE_ROLE,
                "data_admissao": "2023-01-15",
                "telefone": EXAMPLE_EMPLOYEE_PHONE,
                "departamento": "Tecnologia",
                "salario": 5000.00
            }
        }
    )


class FuncionarioUpdateSchema(BaseSchema):
    """
    Schema para atualização de funcionário.
    
    Todos os campos são opcionais, permitindo atualizações parciais.
    Email e data_admissao são campos imutáveis e não podem ser alterados.
    """
    
    nome_completo: Optional[str] = Field(
        None,
        max_length=100,
        description="Nome completo do funcionário",
        examples=[EXAMPLE_EMPLOYEE_NAME]
    )
    
    cargo: Optional[str] = Field(
        None,
        max_length=50,
        description=EMPLOYEE_ROLE_DESCRIPTION,
        examples=["Tech Lead"]
    )
    
    telefone: Optional[str] = Field(
        None,
        max_length=20,
        description="Telefone no formato brasileiro; envie null para removê-lo",
        examples=["(11) 88888-8888"]
    )
    
    departamento: Optional[str] = Field(
        None,
        max_length=50,
        description="Departamento do funcionário; envie null para removê-lo",
        examples=["Arquitetura"]
    )
    
    salario: Optional[Decimal] = Field(
        None,
        description=EMPLOYEE_SALARY_DESCRIPTION,
        examples=[6000.00]
    )

    ativo: Optional[bool] = Field(
        None,
        description="Indica se o funcionário está ativo em projetos"
    )
    
    # Validadores customizados (similares ao create, mas para campos opcionais)
    @field_validator('nome_completo')
    @classmethod
    def validar_nome_completo(cls, v: Optional[str]) -> Optional[str]:
        """Valida e normaliza nome completo."""
        return CustomValidators.validar_nome_completo(v) if v else None
    
    @field_validator('telefone')
    @classmethod
    def validar_telefone(cls, v: Optional[str]) -> Optional[str]:
        """Valida formato de telefone brasileiro."""
        return CustomValidators.validar_telefone_brasileiro(v)
    
    @field_validator('cargo')
    @classmethod
    def validar_cargo(cls, v: Optional[str]) -> Optional[str]:
        """Valida e normaliza cargo."""
        return CustomValidators.normalizar_cargo(v) if v else None
    
    @field_validator('departamento')
    @classmethod
    def validar_departamento(cls, v: Optional[str]) -> Optional[str]:
        """Valida e normaliza departamento."""
        return CustomValidators.normalizar_departamento(v)
    
    @field_validator('salario')
    @classmethod
    def validar_salario(cls, v: Optional[Decimal]) -> Optional[Decimal]:
        """Valida salário."""
        if v is None:
            return None
        return CustomValidators.validar_salario(v)
    
    @model_validator(mode='before')
    @classmethod
    def validar_campos_imutaveis(cls, values: Any) -> Any:
        """
        Valida que campos imutáveis não estão sendo alterados.
        
        Args:
            values: Valores do modelo
            
        Returns:
            Valores validados
            
        Raises:
            ValueError: Se campos imutáveis foram fornecidos
        """
        if isinstance(values, dict):
            campos_imutaveis = ['email', 'data_admissao']
            campos_fornecidos = [campo for campo in campos_imutaveis if campo in values]
            
            if campos_fornecidos:
                raise ValueError(
                    f"Os seguintes campos não podem ser alterados: {', '.join(campos_fornecidos)}"
                )
        
        return values
    
    @model_validator(mode='before')
    @classmethod
    def validar_pelo_menos_um_campo(cls, values: Any) -> Any:
        """
        Valida que pelo menos um campo foi fornecido para atualização.
        
        Args:
            values: Valores do modelo
            
        Returns:
            Valores validados
            
        Raises:
            ValueError: Se nenhum campo foi fornecido
        """
        if isinstance(values, dict):
            campos_mutaveis = {
                "nome_completo",
                "cargo",
                "telefone",
                "departamento",
                "salario",
                "ativo",
            }
            campos_fornecidos = campos_mutaveis.intersection(values)
            campos_com_valor = [
                campo for campo in campos_fornecidos
                if values[campo] is not None
            ]
            campos_removiveis = campos_fornecidos.intersection(
                {"telefone", "departamento"}
            )

            if not campos_fornecidos or (
                not campos_com_valor and not campos_removiveis
            ):
                raise ValueError("Pelo menos um campo deve ser fornecido para atualização")
        
        return values
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "cargo": "Tech Lead",
                "departamento": "Arquitetura",
                "salario": 6000.00
            }
        }
    )


class FuncionarioResponseSchema(BaseSchema, TimestampMixin):
    """
    Schema para resposta de funcionário.
    
    Representa todos os dados de um funcionário que serão retornados pela API,
    incluindo campos calculados e timestamps.
    """
    
    id: str = Field(
        ...,
        description="ID único do funcionário",
        examples=["60d5ecb74b24c3b3d8f8e1a2"]
    )
    
    nome_completo: str = Field(
        ...,
        description="Nome completo do funcionário",
        examples=[EXAMPLE_EMPLOYEE_NAME]
    )
    
    email: str = Field(
        ...,
        description="Email do funcionário",
        examples=[EXAMPLE_EMPLOYEE_EMAIL]
    )
    
    cargo: str = Field(
        ...,
        description=EMPLOYEE_ROLE_DESCRIPTION,
        examples=[EXAMPLE_EMPLOYEE_ROLE]
    )
    
    data_admissao: date = Field(
        ...,
        description="Data de admissão",
        examples=["2023-01-15"]
    )
    
    telefone: Optional[str] = Field(
        None,
        description="Telefone formatado",
        examples=[EXAMPLE_EMPLOYEE_PHONE]
    )
    
    departamento: Optional[str] = Field(
        None,
        description="Departamento do funcionário",
        examples=["Tecnologia"]
    )
    
    salario: Optional[Decimal] = Field(
        None,
        description=EMPLOYEE_SALARY_DESCRIPTION,
        examples=[5000.00]
    )
    
    ativo: bool = Field(
        False,
        description="Indica se o funcionário está ativo",
        examples=[False]
    )
    
    # Campos de timestamp herdados de TimestampMixin
    # created_at: datetime
    # updated_at: datetime
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": "60d5ecb74b24c3b3d8f8e1a2",
                "nome_completo": EXAMPLE_EMPLOYEE_NAME,
                "email": EXAMPLE_EMPLOYEE_EMAIL,
                "cargo": EXAMPLE_EMPLOYEE_ROLE,
                "data_admissao": "2023-01-15",
                "telefone": EXAMPLE_EMPLOYEE_PHONE,
                "departamento": "Tecnologia",
                "salario": 5000.00,
                "ativo": False,
                "created_at": EXAMPLE_EMPLOYEE_TIMESTAMP,
                "updated_at": EXAMPLE_EMPLOYEE_TIMESTAMP
            }
        }
    )


class FuncionarioListQuerySchema(BaseSchema):
    """
    Schema para parâmetros de consulta da listagem de funcionários.
    
    Define parâmetros de paginação e filtros opcionais.
    """
    
    skip: int = Field(
        0,
        ge=0,
        description="Quantidade de registros a ignorar",
        examples=[0]
    )
    
    limit: int = Field(
        10,
        ge=1,
        le=100,
        description="Quantidade máxima de registros retornados",
        examples=[10]
    )

    page: int = Field(1, ge=1, deprecated=True, exclude=True)
    size: int = Field(10, ge=1, le=100, deprecated=True, exclude=True)
    
    departamento: Optional[str] = Field(
        None,
        max_length=50,
        description="Filtro por departamento (opcional)",
        examples=["Tecnologia"]
    )
    
    cargo: Optional[str] = Field(
        None,
        max_length=50,
        description="Filtro por cargo (opcional)",
        examples=["Desenvolvedor"]
    )

    @field_validator('departamento')
    @classmethod
    def normalizar_departamento(cls, value: Optional[str]) -> Optional[str]:
        return CustomValidators.normalizar_departamento(value)

    @field_validator('cargo')
    @classmethod
    def normalizar_cargo(cls, value: Optional[str]) -> Optional[str]:
        return CustomValidators.normalizar_cargo(value) if value else None

    @model_validator(mode="after")
    def aplicar_paginacao_legada(self) -> "FuncionarioListQuerySchema":
        campos_fornecidos = self.model_fields_set
        usa_legado = bool({"page", "size"} & campos_fornecidos)
        usa_atual = bool({"skip", "limit"} & campos_fornecidos)

        if usa_legado and usa_atual:
            raise ValueError("Use skip/limit ou page/size, não ambos")

        if usa_legado:
            object.__setattr__(self, "skip", (self.page - 1) * self.size)
            object.__setattr__(self, "limit", self.size)

        return self
    
    model_config = ConfigDict(
        json_schema_extra={
            "examples": [
                {
                    "skip": 0,
                    "limit": 10
                },
                {
                    "skip": 0,
                    "limit": 20,
                    "departamento": "Tecnologia"
                },
                {
                    "skip": 0,
                    "limit": 10,
                    "cargo": EXAMPLE_EMPLOYEE_ROLE
                },
                {
                    "skip": 15,
                    "limit": 15,
                    "departamento": "RH",
                    "cargo": "Analista"
                }
            ]
        }
    )


class FuncionarioListResponseSchema(BaseSchema, PaginationMixin):
    """
    Schema para resposta da listagem de funcionários.
    
    Inclui a lista de funcionários e metadados de paginação.
    """
    
    funcionarios: List[FuncionarioResponseSchema] = Field(
        ...,
        description="Lista de funcionários encontrados"
    )
    
    # Campos de paginação herdados de PaginationMixin
    # total: int
    # skip: int
    # limit: int
    # has_next: bool
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "funcionarios": [
                    {
                        "id": "60d5ecb74b24c3b3d8f8e1a2",
                        "nome_completo": EXAMPLE_EMPLOYEE_NAME,
                        "email": EXAMPLE_EMPLOYEE_EMAIL,
                        "cargo": EXAMPLE_EMPLOYEE_ROLE,
                        "data_admissao": "2023-01-15",
                        "telefone": EXAMPLE_EMPLOYEE_PHONE,
                        "departamento": "Tecnologia",
                        "ativo": False,
                        "created_at": EXAMPLE_EMPLOYEE_TIMESTAMP,
                        "updated_at": EXAMPLE_EMPLOYEE_TIMESTAMP
                    }
                ],
                "total": 25,
                "skip": 0,
                "limit": 10,
                "has_next": True
            }
        }
    )


class FuncionarioDeleteSchema(BaseSchema):
    """
    Schema para resposta de exclusão de funcionário.
    """
    
    deleted_id: str = Field(
        ...,
        description="ID do funcionário excluído",
        examples=["60d5ecb74b24c3b3d8f8e1a2"]
    )
    
    deleted_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp da exclusão",
        examples=["2024-01-15T10:30:00Z"]
    )
    
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "deleted_id": "60d5ecb74b24c3b3d8f8e1a2",
                "deleted_at": "2024-01-15T10:30:00Z"
            }
        }
    )