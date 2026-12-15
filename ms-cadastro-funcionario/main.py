"""Ponto de entrada compatível com Docker e Uvicorn."""

from app.main import app, create_app, lifespan

__all__ = ["app", "create_app", "lifespan"]

if __name__ == "__main__":
    import uvicorn

    from app.infrastructure.config.settings import get_settings

    settings = get_settings()
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=settings.is_development(),
        log_level=settings.LOG_LEVEL.lower(),
        access_log=True,
    )
