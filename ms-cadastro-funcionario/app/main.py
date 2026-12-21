"""Composição principal da aplicação FastAPI."""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Callable, Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from app.infrastructure.config.settings import Settings, get_settings
from app.infrastructure.dependencies import MongoInfrastructure
from app.domain.repositories.funcionario_repository import AbstractFuncionarioRepository
from app.presentation.api.middleware.exception_handler import get_exception_handlers
from app.presentation.api.middleware.logging_middleware import LoggingMiddleware, MetricsMiddleware
from app.presentation.api.v1 import configure_api_routes
from app.shared.logging import setup_logging


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    infrastructure: MongoInfrastructure = app.state.mongo
    try:
            await infrastructure.initialize()
            logger.info("Serviço iniciado; MongoDB e índices inicializados")
            yield
    except BaseException:
            await infrastructure.shutdown()
            raise
    finally:
            await infrastructure.shutdown()
            logger.info("Serviço finalizado; recursos MongoDB liberados")


def create_app(
    settings: Optional[Settings] = None,
    mongo_factory: Optional[Callable[[], MongoInfrastructure]] = None,
    repository_factory: Optional[Callable[[], AbstractFuncionarioRepository]] = None,
) -> FastAPI:
    """Cria uma aplicação configurável sem estado global de infraestrutura."""
    resolved_settings = settings or get_settings()
    setup_logging(resolved_settings)

    app = FastAPI(
            title="Microserviço de Cadastro de Funcionários",
            description="API para gerenciamento de funcionários da TechNovaMBA Solutions",
            version="1.0.0",
            contact={"name": "TechNovaMBA Solutions", "email": "tech@technovamba.com.br"},
            docs_url="/docs",
            redoc_url="/redoc",
            openapi_url="/openapi.json",
            lifespan=lifespan,
    )

    app.state.settings = resolved_settings
    app.state.mongo = (
        mongo_factory()
        if mongo_factory
        else MongoInfrastructure(settings=resolved_settings)
    )
    app.state.repository_factory = repository_factory

    app.add_middleware(
            CORSMiddleware,
            allow_origins=(
                ["*"] if resolved_settings.is_development()
                else resolved_settings.CORS_ALLOWED_ORIGINS
            ),
            allow_credentials=True,
            allow_methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"],
            allow_headers=["*"],
    )
    app.add_middleware(GZipMiddleware, minimum_size=1000)
    app.add_middleware(MetricsMiddleware)
    app.add_middleware(
            LoggingMiddleware,
            log_requests=True,
            log_responses=True,
            log_body=False,
            log_headers=False,
    )

    for exception_type, handler in get_exception_handlers().items():
            app.add_exception_handler(exception_type, handler)

    configure_api_routes(app)
    return app


app = create_app()
