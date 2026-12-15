"""
Configurações específicas para MongoDB.
"""
from typing import Any, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorClient

from app.infrastructure.config.settings import get_settings


def get_database_config(settings=None) -> Dict[str, Any]:
    """
    Retorna configurações do banco de dados baseadas em variáveis de ambiente.
    
    Returns:
        Dict com configurações do MongoDB
    """
    settings = settings or get_settings()
    return {
        "connection_string": settings.get_mongodb_connection_string(),
        "database_name": settings.DATABASE_NAME,
        "max_pool_size": settings.MONGODB_MAX_POOL_SIZE,
        "min_pool_size": settings.MONGODB_MIN_POOL_SIZE,
        "max_idle_time_ms": settings.MONGODB_MAX_IDLE_TIME_MS,
        "connect_timeout_ms": settings.MONGODB_CONNECT_TIMEOUT_MS,
        "server_selection_timeout_ms": settings.MONGODB_SERVER_SELECTION_TIMEOUT_MS,
    }


def get_mongo_client(
    connection_string: Optional[str] = None,
    **kwargs: Any,
) -> AsyncIOMotorClient:
    """
    Factory para criar cliente Motor com configurações otimizadas.
    
    Args:
        connection_string: URL de conexão (usa padrão se None)
        **kwargs: Configurações adicionais
        
    Returns:
        AsyncIOMotorClient configurado
    """
    config = get_database_config()
    if connection_string is None:
        connection_string = config["connection_string"]

    default_config = {
        "maxPoolSize": config["max_pool_size"],
        "minPoolSize": config["min_pool_size"],
        "maxIdleTimeMS": config["max_idle_time_ms"],
        "connectTimeoutMS": config["connect_timeout_ms"],
        "serverSelectionTimeoutMS": config["server_selection_timeout_ms"],
        "retryWrites": True,
        "w": "majority"
    }
    default_config.update(kwargs)

    return AsyncIOMotorClient(connection_string, **default_config)
