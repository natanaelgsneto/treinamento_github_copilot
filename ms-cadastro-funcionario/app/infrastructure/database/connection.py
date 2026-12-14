"""
Configuração de conexão assíncrona com MongoDB usando Motor.
"""
import logging
from typing import Optional
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo.errors import ConnectionFailure, PyMongoError

logger = logging.getLogger(__name__)


class MongoDBConnection:
    """
    Gerencia uma conexão Motor explicitamente inicializada e encerrada.
    """

    def __init__(self) -> None:
        self._client: Optional[AsyncIOMotorClient] = None
        self._database: Optional[AsyncIOMotorDatabase] = None
    
    async def connect(
        self, 
        connection_string: str, 
        database_name: str,
        max_pool_size: int = 10,
        min_pool_size: int = 1,
        max_idle_time_ms: int = 30000,
        connect_timeout_ms: int = 5000,
        server_selection_timeout_ms: int = 5000
    ) -> None:
        """
        Estabelece conexão com MongoDB com configurações otimizadas.
        
        Args:
            connection_string: URL de conexão do MongoDB
            database_name: Nome do banco de dados
            max_pool_size: Máximo de conexões no pool
            min_pool_size: Mínimo de conexões no pool
            max_idle_time_ms: Tempo máximo de idle das conexões
            connect_timeout_ms: Timeout de conexão
            server_selection_timeout_ms: Timeout de seleção do servidor
        """
        if self._client is not None:
            raise RuntimeError("A conexão MongoDB já foi inicializada.")

        client = AsyncIOMotorClient(
            connection_string,
            maxPoolSize=max_pool_size,
            minPoolSize=min_pool_size,
            maxIdleTimeMS=max_idle_time_ms,
            connectTimeoutMS=connect_timeout_ms,
            serverSelectionTimeoutMS=server_selection_timeout_ms,
        )
        try:
            await client.admin.command("ping")
        except PyMongoError as exc:
            client.close()
            logger.error("Falha ao conectar com MongoDB: %s", exc)
            raise ConnectionFailure(f"Erro ao conectar com MongoDB: {exc}") from exc
        except BaseException:
            client.close()
            raise

        self._client = client
        self._database = client[database_name]
        logger.info(
            "MongoDB conectado: %s (pool: %s-%s)",
            database_name,
            min_pool_size,
            max_pool_size,
        )
    
    async def disconnect(self) -> None:
        """
        Fecha todas as conexões com MongoDB.
        """
        if self._client is not None:
            self._client.close()
            self._client = None
            self._database = None
            logger.info("MongoDB desconectado.")
    
    def get_database(self) -> AsyncIOMotorDatabase:
        """
        Retorna a instância do banco de dados.
        
        Returns:
            AsyncIOMotorDatabase: Instância do banco
            
        Raises:
            RuntimeError: Se não estiver conectado
        """
        if self._database is None:
            raise RuntimeError(
                "MongoDB não está conectado. Execute connect() primeiro."
            )
        return self._database
    
    def get_client(self) -> AsyncIOMotorClient:
        """
        Retorna o cliente MongoDB.
        
        Returns:
            AsyncIOMotorClient: Cliente MongoDB
            
        Raises:
            RuntimeError: Se não estiver conectado
        """
        if self._client is None:
            raise RuntimeError(
                "MongoDB não está conectado. Execute connect() primeiro."
            )
        return self._client
    
    @property
    def is_connected(self) -> bool:
        """
        Verifica se está conectado ao MongoDB.
        
        Returns:
            bool: True se conectado, False caso contrário
        """
        return self._client is not None and self._database is not None
