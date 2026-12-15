"""Recursos de infraestrutura associados ao ciclo de vida da aplicação."""

import logging
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.infrastructure.config.database import get_database_config
from app.infrastructure.database.connection import MongoDBConnection
from app.infrastructure.database.database_manager import DatabaseManager

logger = logging.getLogger(__name__)


class MongoInfrastructure:
    """Mantém o cliente MongoDB e o gerenciador da instância atual da aplicação."""

    def __init__(self, settings=None) -> None:
        self.connection: Optional[MongoDBConnection] = None
        self.database_manager: Optional[DatabaseManager] = None
        self.settings = settings

    async def initialize(self) -> None:
        if self.connection is not None:
            raise RuntimeError("A infraestrutura MongoDB já foi inicializada.")

        config = get_database_config(self.settings)
        connection = MongoDBConnection()
        try:
            await connection.connect(
                connection_string=config["connection_string"],
                database_name=config["database_name"],
                max_pool_size=config["max_pool_size"],
                min_pool_size=config["min_pool_size"],
                max_idle_time_ms=config["max_idle_time_ms"],
                connect_timeout_ms=config["connect_timeout_ms"],
                server_selection_timeout_ms=config["server_selection_timeout_ms"],
            )
            database_manager = DatabaseManager(connection.get_database())
            await database_manager.initialize()
        except BaseException:
            await connection.disconnect()
            raise

        self.connection = connection
        self.database_manager = database_manager
        logger.info("Infraestrutura MongoDB inicializada.")

    async def shutdown(self) -> None:
        if self.connection is not None:
            await self.connection.disconnect()
        self.connection = None
        self.database_manager = None

    def get_database(self) -> AsyncIOMotorDatabase:
        if self.connection is None:
            raise RuntimeError("Banco de dados não foi inicializado.")
        return self.connection.get_database()

    def get_database_manager(self) -> DatabaseManager:
        if self.database_manager is None:
            raise RuntimeError("Database manager não foi inicializado.")
        return self.database_manager
