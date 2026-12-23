"""Minimal FastAPI application entry point."""

from fastapi import FastAPI

from app.infrastructure.config.settings import get_settings

settings = get_settings()

app = FastAPI(
    title="Microserviço de Cadastro de Funcionários",
    version="0.1.0",
    description="Estrutura inicial do serviço.",
)
