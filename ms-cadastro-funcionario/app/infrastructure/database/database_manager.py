"""
Gerenciamento do banco de dados MongoDB.
"""
import logging
from typing import Any, Dict
from motor.motor_asyncio import AsyncIOMotorDatabase
from pymongo import IndexModel, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure

logger = logging.getLogger(__name__)


class DatabaseManager:
    """
    Gerencia inicialização, índices e operações de manutenção do banco.
    """
    
    def __init__(self, database: AsyncIOMotorDatabase) -> None:
        self.database = database
        self.collection_name = "funcionarios"
    
    async def initialize(self) -> None:
        """
        Inicializa o banco de dados criando coleções e índices necessários.
        """
        await self.database.command("ping")
        logger.info("Conexão MongoDB estabelecida.")
        await self.create_indexes()
        logger.info("Banco de dados inicializado.")
    
    async def create_indexes(self) -> None:
        """
        Cria índices otimizados para performance das queries.
        """
        collection = self.database[self.collection_name]
        
        indexes = [
            IndexModel(
                [("email", ASCENDING)],
                unique=True,
                name="idx_email_unique",
            ),
            IndexModel(
                [("departamento", ASCENDING)],
                name="idx_departamento",
            ),
            IndexModel(
                [("cargo", ASCENDING)],
                name="idx_cargo",
            ),
            IndexModel(
                [("created_at", DESCENDING)],
                name="idx_created_at",
            ),
        ]
        created_indexes = await collection.create_indexes(indexes)
        logger.info("Índices garantidos: %s", ", ".join(created_indexes))
    
    async def health_check(self) -> Dict[str, Any]:
        """
        Verifica a saúde da conexão com o banco de dados.
        
        Returns:
            Dict com informações de saúde
        """
        try:
            # Ping no servidor
            await self.database.command("ping")
            
            # Verificar coleção
            collection = self.database[self.collection_name]
            count = await collection.count_documents({})
            
            # Verificar índices
            indexes = await collection.list_indexes().to_list(length=None)
            index_count = len(indexes)
            
            # Estatísticas da coleção
            stats = await self.database.command("collStats", self.collection_name)
            
            return {
                "status": "healthy",
                "database_name": self.database.name,
                "collection_name": self.collection_name,
                "document_count": count,
                "index_count": index_count,
                "collection_size_bytes": stats.get("size", 0),
                "storage_size_bytes": stats.get("storageSize", 0),
                "indexes": [idx["name"] for idx in indexes]
            }
            
        except ConnectionFailure as e:
            logger.error(f"❌ Falha de conexão no health check: {e}")
            return {
                "status": "unhealthy",
                "error": f"Connection failure: {e}",
                "database_name": self.database.name
            }
        except Exception as e:
            logger.error(f"❌ Erro no health check: {e}")
            return {
                "status": "unhealthy", 
                "error": str(e),
                "database_name": self.database.name
            }
    
    async def get_collection_stats(self) -> Dict[str, Any]:
        """
        Retorna estatísticas detalhadas da coleção.
        
        Returns:
            Dict com estatísticas da coleção
        """
        try:
            collection = self.database[self.collection_name]
            
            # Contar documentos
            total_docs = await collection.count_documents({})
            active_docs = await collection.count_documents({"ativo": True})
            
            # Estatísticas por departamento
            pipeline = [
                {"$group": {
                    "_id": "$departamento", 
                    "count": {"$sum": 1}
                }},
                {"$sort": {"count": -1}}
            ]
            dept_stats = await collection.aggregate(pipeline).to_list(length=None)
            
            # Estatísticas por cargo
            pipeline = [
                {"$group": {
                    "_id": "$cargo", 
                    "count": {"$sum": 1}
                }},
                {"$sort": {"count": -1}}
            ]
            cargo_stats = await collection.aggregate(pipeline).to_list(length=None)
            
            return {
                "total_funcionarios": total_docs,
                "funcionarios_ativos": active_docs,
                "funcionarios_inativos": total_docs - active_docs,
                "por_departamento": dept_stats,
                "por_cargo": cargo_stats
            }
            
        except Exception as e:
            logger.error(f"❌ Erro ao obter estatísticas: {e}")
            raise
    
    async def drop_all_indexes(self) -> None:
        """
        Remove todos os índices (exceto _id) - usado para manutenção.
        """
        try:
            collection = self.database[self.collection_name]
            await collection.drop_indexes()
            logger.info("✅ Todos os índices foram removidos")
        except Exception as e:
            logger.error(f"❌ Erro ao remover índices: {e}")
            raise
