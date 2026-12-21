"""
Dependências do FastAPI para injeção de dependências.

Este módulo define as dependências que serão injetadas nos endpoints
para fornecer instâncias de controllers, coordinators e validadores.
"""

from typing import Annotated
from datetime import datetime, timezone
from fastapi import Depends, Path, HTTPException, Request, status
import re

from app.application.coordinator import ApplicationCoordinator, ApplicationCoordinatorFactory
from app.infrastructure.repositories.funcionario_repository_impl import FuncionarioRepositoryImpl
from app.domain.repositories.funcionario_repository import AbstractFuncionarioRepository
from app.presentation.api.controllers.funcionario_controller import FuncionarioController


# ==========================================
# VALIDADORES DE PARÂMETROS
# ==========================================

def validate_object_id(funcionario_id: str = Path(..., description="ID único do funcionário")) -> str:
    """
    Valida se o ID fornecido é um ObjectId válido do MongoDB.
    
    Args:
        funcionario_id: ID para validar
        
    Returns:
        ID validado
        
    Raises:
        HTTPException: Se o ID não for válido
    """
    # Padrão ObjectId: 24 caracteres hexadecimais
    object_id_pattern = r'^[a-f\d]{24}$'
    
    if not re.match(object_id_pattern, funcionario_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": "INVALID_ID",
                "message": "ID deve ser um ObjectId válido do MongoDB (24 caracteres hexadecimais)",
                "received_id": funcionario_id
            }
        )
    
    return funcionario_id


def validate_pagination_params(
    skip: int = 0,
    limit: int = 10
) -> dict:
    """
    Valida os parâmetros de paginação.
    
    Args:
        skip: Quantidade de registros a ignorar
        limit: Quantidade máxima de registros (1-100)
        
    Returns:
        Dict com parâmetros validados
        
    Raises:
        HTTPException: Se parâmetros inválidos
    """
    if skip < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": "INVALID_SKIP",
                "message": "Skip deve ser maior ou igual a zero",
                "received_skip": skip
            }
        )
    
    if limit < 1 or limit > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "success": False,
                "error": "INVALID_LIMIT",
                "message": "Limit deve estar entre 1 e 100",
                "received_limit": limit
            }
        )
    
    return {
        "skip": skip,
        "limit": limit,
    }


# ==========================================
# DEPENDÊNCIAS DE INFRAESTRUTURA
# ==========================================

async def get_mongodb_connection(request: Request):
    """
    Fornece conexão com MongoDB já inicializada.
    
    Returns:
        AsyncIOMotorDatabase: Instância do banco de dados
    """
    infrastructure = getattr(request.app.state, "mongo", None)
    if infrastructure is None or not hasattr(infrastructure, "get_database"):
        raise RuntimeError("Infraestrutura MongoDB não foi inicializada.")
    return infrastructure.get_database()


async def get_funcionario_repository(
    request: Request,
) -> AbstractFuncionarioRepository:
    """
    Fornece repositório de funcionário configurado.
    
    Args:
        database: Instância do banco de dados MongoDB
        
    Returns:
        Instância do repositório
    """
    repository_factory = getattr(request.app.state, "repository_factory", None)
    if repository_factory is not None:
        return repository_factory()

    database = await get_mongodb_connection(request)
    return FuncionarioRepositoryImpl(database["funcionarios"])


# ==========================================
# DEPENDÊNCIAS DE APLICAÇÃO
# ==========================================

async def get_application_coordinator(
    repository: Annotated[AbstractFuncionarioRepository, Depends(get_funcionario_repository)]
) -> ApplicationCoordinator:
    """
    Fornece coordinator de aplicação configurado.
    
    Args:
        repository: Repositório injetado
        
    Returns:
        Instância do coordinator
    """
    factory = ApplicationCoordinatorFactory()
    coordinator = await factory.create(repository)
    return coordinator


# ==========================================
# DEPENDÊNCIAS DE APRESENTAÇÃO
# ==========================================

async def get_funcionario_controller(
    coordinator: Annotated[ApplicationCoordinator, Depends(get_application_coordinator)]
) -> FuncionarioController:
    """
    Fornece controller de funcionário configurado.
    
    Args:
        coordinator: Coordinator de aplicação injetado
        
    Returns:
        Instância do controller
    """
    return FuncionarioController(coordinator)


# ==========================================
# DEPENDÊNCIAS DE VALIDAÇÃO
# ==========================================

# Type aliases para melhor legibilidade
ValidObjectId = Annotated[str, Depends(validate_object_id)]
PaginationParams = Annotated[dict, Depends(validate_pagination_params)]
FuncionarioControllerDep = Annotated[FuncionarioController, Depends(get_funcionario_controller)]
ApplicationCoordinatorDep = Annotated[ApplicationCoordinator, Depends(get_application_coordinator)]


# ==========================================
# DEPENDÊNCIAS DE HEALTH CHECK
# ==========================================

async def get_health_dependencies() -> dict:
    """
    Fornece dependências necessárias para health check.
    
    Returns:
        Dict com informações para verificação de saúde
    """
    import psutil
    import time
    from datetime import datetime
    
    from app.infrastructure.config.settings import get_settings
    settings = get_settings()
    return {
        "start_time": time.time(),
        "version": "1.0.0",
        "environment": settings.ENVIRONMENT,
        "timestamp": datetime.now(timezone.utc),
        "memory_usage": psutil.virtual_memory().percent,
        "cpu_usage": psutil.cpu_percent(interval=1)
    }


# ==========================================
# DEPENDÊNCIAS DE AUTENTICAÇÃO (FUTURO)
# ==========================================

async def get_current_user():
    """Fail explicitly until an authentication provider is configured."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Autenticação ainda não está configurada.",
    )


async def require_admin_role():
    """Fail explicitly until authentication and role checks are configured."""
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Autorização por função ainda não está configurada.",
    )

# ==========================================
# DEPENDÊNCIAS CUSTOMIZADAS
# ==========================================

class DependencyProvider:
    """
    Provider centralizado para dependências personalizadas.
    
    Facilita testes e configurações alternativas.
    """
    
    def __init__(self):
        self._overrides = {}
    
    def override(self, dependency_name: str, override_value):
        """
        Permite override de dependências para testes.
        
        Args:
            dependency_name: Nome da dependência
            override_value: Valor substituto
        """
        self._overrides[dependency_name] = override_value
    
    def get_override(self, dependency_name: str):
        """
        Obtém override se existir.
        
        Args:
            dependency_name: Nome da dependência
            
        Returns:
            Override ou None
        """
        return self._overrides.get(dependency_name)
    
    def clear_overrides(self):
        """Limpa todos os overrides."""
        self._overrides.clear()


# Instância global do provider
dependency_provider = DependencyProvider()


# ==========================================
# DEPENDÊNCIAS DE CONFIGURAÇÃO
# ==========================================

async def get_api_config() -> dict:
    """
    Fornece configurações da API.
    
    Returns:
        Dict com configurações
    """
    settings = get_settings()
    return {
        "title": "Microserviço de Cadastro de Funcionários",
        "version": "1.0.0",
        "description": "API para gerenciamento de funcionários da TechNovaMBA Solutions",
        "cors_origins": (["*"] if settings.is_development() else settings.CORS_ALLOWED_ORIGINS),
        "request_timeout": 30,
        "max_request_size": 1024 * 1024,  # 1MB
        "rate_limit": {
            "requests": 100,
            "window": 60  # segundos
        }
    }


# ==========================================
# UTILITÁRIOS DE DEPENDÊNCIA
# ==========================================

def create_dependency_override(original_dependency, override_value):
    """
    Cria uma função de dependência que retorna um valor específico.
    
    Útil para testes unitários.
    
    Args:
        original_dependency: Dependência original
        override_value: Valor para override
        
    Returns:
        Função de dependência
    """
    async def override_dependency():
        return override_value
    
    override_dependency.__name__ = f"override_{getattr(original_dependency, '__name__', 'dependency')}"
    return override_dependency


def validate_dependency_chain():
    """
    Valida se todas as dependências estão configuradas corretamente.
    
    Returns:
        bool: True se válidas
        
    Raises:
        ValueError: Se houver problema na configuração
    """
    try:
        # Testa criação do coordinator
        ApplicationCoordinatorFactory()
        return True
        
    except Exception as e:
        raise ValueError(f"Erro na configuração de dependências: {str(e)}")


# ==========================================
# MIDDLEWARE DE DEPENDÊNCIAS
# ==========================================

class DependencyMiddleware:
    """
    Middleware para gerenciar ciclo de vida de dependências.
    
    Garante que recursos sejam adequadamente limpos.
    """
    
    def __init__(self):
        self._active_connections = []
        self._active_repositories = []
    
    async def setup_request(self):
        """Configura dependências para uma requisição."""
        pass
    
    async def cleanup_request(self):
        """Limpa recursos após uma requisição."""
        # Fechar conexões ativas
        for connection in self._active_connections:
            try:
                await connection.close()
            except Exception:
                pass  # Log error in production
        
        self._active_connections.clear()
        self._active_repositories.clear()
    
    def track_connection(self, connection):
        """Rastreia conexão para limpeza posterior."""
        self._active_connections.append(connection)
    
    def track_repository(self, repository):
        """Rastreia repositório para limpeza posterior."""
        self._active_repositories.append(repository)


# Instância global do middleware
dependency_middleware = DependencyMiddleware()


# ==========================================
# EXPORTAÇÕES PARA USO NOS ROUTERS
# ==========================================

__all__ = [
    # Validadores
    "validate_object_id",
    "validate_pagination_params",
    
    # Dependências principais
    "get_funcionario_controller",
    "get_application_coordinator", 
    "get_funcionario_repository",
    "get_mongodb_connection",
    
    # Type aliases
    "ValidObjectId",
    "PaginationParams", 
    "FuncionarioControllerDep",
    "ApplicationCoordinatorDep",
    
    # Health check
    "get_health_dependencies",
    
    # Configuração
    "get_api_config",
    
    # Utilitários
    "dependency_provider",
    "dependency_middleware",
    "create_dependency_override",
    "validate_dependency_chain"
]
