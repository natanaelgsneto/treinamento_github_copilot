"""
Infrastructure Layer - Camada de Infraestrutura

Contém implementações concretas de repositórios, configurações de banco de dados
e outras dependências externas.
"""

from app.infrastructure.dependencies import MongoInfrastructure

from app.infrastructure.repositories.funcionario_repository_impl import FuncionarioRepositoryImpl
from app.infrastructure.database.connection import MongoDBConnection
from app.infrastructure.database.database_manager import DatabaseManager

__all__ = [
    # Classes principais
    "MongoInfrastructure",
    "FuncionarioRepositoryImpl",
    "MongoDBConnection",
    "DatabaseManager"
]
