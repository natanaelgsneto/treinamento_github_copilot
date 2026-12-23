"""
Endpoints para operações CRUD de funcionários.

Este módulo implementa todos os endpoints REST para gerenciamento
de funcionários, incluindo validações, filtros e paginação.
"""

from typing import Optional, Dict, Any
from fastapi import APIRouter, HTTPException, status, Query
from pydantic import EmailStr, ValidationError

from app.presentation.schemas import (
    FuncionarioCreateSchema,
    FuncionarioUpdateSchema,
    FuncionarioResponseSchema,
    FuncionarioListQuerySchema,
    FuncionarioListResponseSchema,
    SuccessResponseSchema
)
from app.presentation.api.dependencies import (
    ValidObjectId,
    FuncionarioControllerDep
)
from app.application.exceptions import (
    ValidationException,
    BusinessRuleException,
    ResourceNotFoundException,
    DuplicateResourceException
)


# Router para funcionários
router = APIRouter(prefix="/funcionarios", tags=["Funcionários"])


# ==========================================
# ENDPOINTS CRUD
# ==========================================

@router.post(
    "",
    response_model=SuccessResponseSchema[FuncionarioResponseSchema],
    status_code=status.HTTP_201_CREATED,
    summary="Criar Funcionário",
    description="Cadastra um novo funcionário no sistema com validações completas",
    responses={
        201: {
            "description": "Funcionário criado com sucesso",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "Funcionário criado com sucesso",
                        "data": {
                            "id": "507f1f77bcf86cd799439011",
                            "nome_completo": "João Silva Santos",
                            "email": "joao.silva@empresa.com.br",
                            "telefone": "(11) 99999-9999",
                            "data_admissao": "2020-01-15",
                            "cargo": "Desenvolvedor Pleno",
                            "departamento": "Tecnologia",
                            "ativo": False,
                            "created_at": "2024-01-15T10:30:00Z",
                            "updated_at": "2024-01-15T10:30:00Z"
                        },
                        "timestamp": "2024-01-15T10:30:00Z"
                    }
                }
            }
        },
        400: {"description": "Dados inválidos na requisição"},
        409: {"description": "Email já existe no sistema"},
        422: {"description": "Erro de validação nos dados"},
        500: {"description": "Erro interno inesperado"}
    }
)
async def criar_funcionario(
    funcionario_data: FuncionarioCreateSchema,
    controller: FuncionarioControllerDep
) -> SuccessResponseSchema[FuncionarioResponseSchema]:
    """
    Cria um novo funcionário no sistema.
    
    **Campos obrigatórios:** nome_completo, email, cargo e data_admissao.
    
    Telefone e departamento são opcionais. O e-mail deve ser único.
    
    Args:
        funcionario_data: Dados do funcionário para criação
        controller: Controller injetado automaticamente
        
    Returns:
        Resposta com dados do funcionário criado
        
    Raises:
        HTTPException: Em caso de validação, duplicação ou erro de negócio
    """
    try:
        return await controller.criar_funcionario(funcionario_data)
    except DuplicateResourceException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "success": False,
                "error": "DUPLICATE_EMAIL",
                "message": str(e),
                "field": "email"
            }
        )
    except ValidationException as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "success": False,
                "error": "VALIDATION_ERROR",
                "message": str(e),
                "details": getattr(e, 'errors', [])
            }
        )
    except BusinessRuleException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": "BUSINESS_RULE_ERROR",
                "message": str(e)
            }
        )


@router.get(
    "",
    response_model=SuccessResponseSchema[FuncionarioListResponseSchema],
    status_code=status.HTTP_200_OK,
    summary="Listar Funcionários",
    description="Lista funcionários com filtros opcionais e paginação",
    responses={
        200: {
            "description": "Lista de funcionários retornada com sucesso",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "message": "25 funcionários encontrados",
                        "data": {
                            "funcionarios": [
                                {
                                    "id": "507f1f77bcf86cd799439011",
                                    "nome_completo": "João Silva Santos",
                                    "email": "joao.silva@empresa.com.br",
                                    "cargo": "Desenvolvedor Pleno",
                                    "data_admissao": "2023-01-15",
                                    "departamento": "Tecnologia",
                                    "ativo": False,
                                    "created_at": "2024-01-15T10:00:00Z",
                                    "updated_at": "2024-01-15T10:00:00Z"
                                }
                            ],
                            "total": 25,
                            "skip": 0,
                            "limit": 10,
                            "has_next": True
                        }
                    }
                }
            },
        },
        422: {"description": "Parâmetros de filtro ou paginação inválidos"},
        500: {"description": "Erro interno inesperado"},
    }
)
async def listar_funcionarios(
    controller: FuncionarioControllerDep,
    # Paginação canônica
    skip: Optional[int] = Query(
        None,
        ge=0,
        description="Quantidade de registros a ignorar (padrão: 0)",
        examples=[0],
    ),
    limit: Optional[int] = Query(
        None,
        ge=1,
        le=100,
        description="Quantidade máxima de registros (padrão: 10, máximo: 100)",
        examples=[10],
    ),
    # Compatibilidade temporária com clientes existentes
    page: Optional[int] = Query(
        None,
        ge=1,
        deprecated=True,
        description="Parâmetro legado; prefira skip/limit",
        examples=[1],
    ),
    size: Optional[int] = Query(
        None,
        ge=1,
        le=100,
        deprecated=True,
        description="Parâmetro legado; prefira skip/limit",
        examples=[10],
    ),
    # Filtros opcionais
    departamento: Optional[str] = Query(
        None,
        max_length=50,
        description="Filtro por departamento (opcional)",
        examples=["Tecnologia"]
    ),
    cargo: Optional[str] = Query(
        None,
        max_length=50,
        description="Filtro por cargo (opcional)",
        examples=["Desenvolvedor Senior"]
    )
) -> SuccessResponseSchema[FuncionarioListResponseSchema]:
    """
    Lista funcionários com paginação e filtros opcionais.
    
    **Paginação:**
    - skip: Quantidade de registros a ignorar (padrão: 0)
    - limit: Quantidade máxima de registros (padrão: 10, máximo: 100)
    - page/size: Parâmetros legados, ainda aceitos temporariamente
    
    **Filtros opcionais:**
    - departamento: Filtra funcionários por departamento
    - cargo: Filtra funcionários por cargo
    
    Args:
        controller: Controller injetado
        skip: Quantidade de registros a ignorar
        limit: Quantidade máxima de registros
        page: Número de página legado
        size: Tamanho da página legado
        departamento: Filtro por departamento (opcional)
        cargo: Filtro por cargo (opcional)
        
    Returns:
        Lista paginada de funcionários
    """
    try:
        # Construir schema de consulta com paginação e filtros.
        query_values = {
            key: value
            for key, value in {
                "skip": skip,
                "limit": limit,
                "page": page,
                "size": size,
                "departamento": departamento,
                "cargo": cargo,
            }.items()
            if value is not None
        }
        query_schema = FuncionarioListQuerySchema(**query_values)
        
        return await controller.listar_funcionarios(query_schema)
        
    except (ValidationException, ValidationError) as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "success": False,
                "error": "INVALID_FILTERS",
                "message": str(e)
            }
        )


@router.get(
    "/{funcionario_id}",
    response_model=SuccessResponseSchema[FuncionarioResponseSchema],
    status_code=status.HTTP_200_OK,
    summary="Buscar Funcionário por ID",
    description="Retorna dados completos de um funcionário específico",
    responses={
        200: {"description": "Funcionário encontrado"},
        400: {"description": "ID inválido"},
        404: {"description": "Funcionário não encontrado"},
        500: {"description": "Erro interno inesperado"}
    }
)
async def buscar_funcionario(
    funcionario_id: ValidObjectId,
    controller: FuncionarioControllerDep
) -> SuccessResponseSchema[FuncionarioResponseSchema]:
    """
    Busca funcionário por ID.
    
    **Validações:**
    - ID deve ser um ObjectId válido (24 caracteres hexadecimais)
    - Funcionário deve existir no sistema
    
    Args:
        funcionario_id: ID único do funcionário
        controller: Controller injetado
        
    Returns:
        Dados completos do funcionário
        
    Raises:
        HTTPException: Se ID inválido ou funcionário não encontrado
    """
    try:
        return await controller.buscar_funcionario(funcionario_id)
    except ResourceNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": "FUNCIONARIO_NOT_FOUND",
                "message": str(e),
                "funcionario_id": funcionario_id
            }
        )


@router.put(
    "/{funcionario_id}",
    response_model=SuccessResponseSchema[FuncionarioResponseSchema],
    status_code=status.HTTP_200_OK,
    summary="Atualizar Funcionário",
    description="Atualiza dados de um funcionário (campos imutáveis protegidos)",
    responses={
        200: {"description": "Funcionário atualizado com sucesso"},
        400: {"description": "Dados inválidos"},
        404: {"description": "Funcionário não encontrado"},
        422: {"description": "Tentativa de alterar campos imutáveis"},
        500: {"description": "Erro interno inesperado"}
    }
)
async def atualizar_funcionario(
    funcionario_id: ValidObjectId,
    funcionario_data: FuncionarioUpdateSchema,
    controller: FuncionarioControllerDep
) -> SuccessResponseSchema[FuncionarioResponseSchema]:
    """
    Atualiza dados de um funcionário.
    
    **Campos imutáveis (não podem ser alterados):**
    - email e data_admissao
    
    **Campos atualizáveis:**
    - nome_completo, telefone, cargo, departamento, salário e ativo
    
    **Validações mantidas:**
    - Todos os validadores aplicados na criação
    - Verificação de campos imutáveis
    
    Args:
        funcionario_id: ID do funcionário para atualizar
        funcionario_data: Novos dados (campos opcionais)
        controller: Controller injetado
        
    Returns:
        Dados atualizados do funcionário
        
    Raises:
        HTTPException: Para vários cenários de erro
    """
    try:
        return await controller.atualizar_funcionario(funcionario_id, funcionario_data)
    except ResourceNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": "FUNCIONARIO_NOT_FOUND",
                "message": str(e),
                "funcionario_id": funcionario_id
            }
        )
    except ValidationException as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail={
                "success": False,
                "error": "VALIDATION_ERROR",
                "message": str(e),
                "details": getattr(e, 'errors', [])
            }
        )
    except BusinessRuleException as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": "BUSINESS_RULE_ERROR",
                "message": str(e)
            }
        )


@router.delete(
    "/{funcionario_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Excluir Funcionário",
    description="Remove um funcionário do sistema (com validações de negócio)",
    responses={
        204: {"description": "Funcionário excluído com sucesso"},
        400: {"description": "ID inválido"},
        404: {"description": "Funcionário não encontrado"},
        409: {"description": "Funcionário ativo em projetos - exclusão não permitida"},
        500: {"description": "Erro interno inesperado"}
    }
)
async def excluir_funcionario(
    funcionario_id: ValidObjectId,
    controller: FuncionarioControllerDep
) -> None:
    """
    Exclui um funcionário do sistema.
    
    **Regra de negócio:**
    - Funcionários ativos em projetos não podem ser excluídos
    
    **Validações:**
    - ID deve ser válido
    - Funcionário deve existir
    - Não pode estar ativo em projetos
    
    Args:
        funcionario_id: ID do funcionário para excluir
        controller: Controller injetado
        
    Returns:
        Status 204 (No Content) em caso de sucesso
        
    Raises:
        HTTPException: Para vários cenários de erro
    """
    try:
        await controller.excluir_funcionario(funcionario_id)
        # FastAPI retorna automaticamente 204 para None
        return None
    except ResourceNotFoundException as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={
                "success": False,
                "error": "FUNCIONARIO_NOT_FOUND",
                "message": str(e),
                "funcionario_id": funcionario_id
            }
        )
    except BusinessRuleException as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail={
                "success": False,
                "error": "DELETION_NOT_ALLOWED",
                "message": str(e),
                "funcionario_id": funcionario_id
            }
        )


# ==========================================



# ==========================================
# ENDPOINTS DE VALIDAÇÃO
# ==========================================

@router.post(
    "/validar/email",
    status_code=status.HTTP_200_OK,
    summary="Validar Email Único",
    description="Verifica se um email está disponível para uso"
)
async def validar_email_unico(
    controller: FuncionarioControllerDep,
    email: EmailStr = Query(..., description="Email para validar")
) -> Dict[str, Any]:
    """
    Valida se um email está disponível para uso.
    
    Útil para validação em tempo real durante preenchimento de formulários.
    
    Args:
        email: Email para validar
        controller: Controller injetado
        
    Returns:
        Resultado da validação
    """
    disponivel = await controller.email_disponivel(str(email))
    return {
        "success": True,
        "email": str(email),
        "disponivel": disponivel,
        "message": (
            "Email disponível para uso"
            if disponivel
            else "Email já está cadastrado"
        ),
    }


@router.post(
    "/validar/cpf",
    status_code=status.HTTP_200_OK,
    summary="Validar CPF",
    description="Valida formato e dígitos verificadores de um CPF"
)
async def validar_cpf(
    cpf: str = Query(..., description="CPF para validar")
) -> Dict[str, Any]:
    """
    Valida CPF usando algoritmo da Receita Federal.
    
    Args:
        cpf: CPF para validar
        
    Returns:
        Resultado da validação
    """
    from app.application.validators import CPFValidator

    cpf_valido = CPFValidator().validate(cpf)
    return {
        "success": True,
        "cpf": cpf,
        "valido": cpf_valido,
        "message": "CPF válido" if cpf_valido else "CPF inválido",
    }
