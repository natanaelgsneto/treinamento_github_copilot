"""
Endpoints de health check da aplicação.

Este módulo implementa endpoints para verificação de saúde
da aplicação, banco de dados e dependências.
"""

import time
import os
import platform
from datetime import datetime, timezone
from typing import Dict, Any

from fastapi import APIRouter, Depends, Request, status
from fastapi.responses import JSONResponse
from app.infrastructure.config.settings import get_settings

from app.presentation.schemas import (
    HealthCheckResponseSchema,
    ApplicationHealthSchema,
    DatabaseHealthSchema,
    LivenessProbeSchema,
    ReadinessProbeSchema,
    MetricsSchema,
    HealthStatus
)
from app.presentation.api.dependencies import (
    get_health_dependencies,
    get_mongodb_connection,
    get_application_coordinator
)


# Router para health check
router = APIRouter(prefix="/health", tags=["Health Check"])

# Tempo de início da aplicação
START_TIME = time.time()


@router.get(
    "/",
    response_model=HealthCheckResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="Health Check Completo",
    description="Verifica saúde geral da aplicação incluindo banco de dados e dependências"
)
async def health_check(
    request: Request,
    health_deps: Dict[str, Any] = Depends(get_health_dependencies)
) -> HealthCheckResponseSchema:
    """
    Endpoint principal de health check.
    
    Verifica o status de todos os componentes da aplicação:
    - Status da aplicação
    - Conectividade com MongoDB
    - Métricas de performance
    
    Returns:
        Status completo de saúde da aplicação
    """
    start_check = time.time()
    
    try:
        # Status da aplicação
        app_health = ApplicationHealthSchema(
            status=HealthStatus.HEALTHY,
            message="Aplicação funcionando normalmente",
            version=health_deps.get("version", "1.0.0"),
            uptime_seconds=time.time() - START_TIME,
            environment=health_deps.get("environment", "development"),
            memory_usage_mb=health_deps.get("memory_usage", 0),
            last_check=datetime.now(timezone.utc)
        )
        
        # Verificar banco de dados
        db_health = await _check_database_health(request)
        
        # Status geral baseado nos componentes
        overall_status = HealthStatus.HEALTHY
        if (app_health.status != HealthStatus.HEALTHY or 
            db_health.status != HealthStatus.HEALTHY):
            overall_status = HealthStatus.DEGRADED
        
        total_time = (time.time() - start_check) * 1000  # em ms
        
        health_response = HealthCheckResponseSchema(
            status=overall_status,
            timestamp=datetime.now(timezone.utc),
            application=app_health,
            database=db_health,
            total_response_time_ms=total_time
        )
        
        return health_response
        
    except Exception as e:
        # Em caso de erro, retornar status degradado
        app_health = ApplicationHealthSchema(
            status=HealthStatus.UNHEALTHY,
            message=f"Erro na verificação de saúde: {str(e)}",
            version="1.0.0",
            uptime_seconds=time.time() - START_TIME,
            environment="unknown",
            last_check=datetime.now(timezone.utc)
        )
        
        db_health = DatabaseHealthSchema(
            status=HealthStatus.UNKNOWN,
            message="Não foi possível verificar o banco de dados",
            last_check=datetime.now(timezone.utc)
        )
        
        health_response = HealthCheckResponseSchema(
            status=HealthStatus.UNHEALTHY,
            timestamp=datetime.now(timezone.utc),
            application=app_health,
            database=db_health,
            total_response_time_ms=(time.time() - start_check) * 1000
        )
        
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=health_response.model_dump()
        )


@router.get(
    "/liveness",
    response_model=LivenessProbeSchema,
    status_code=status.HTTP_200_OK,
    summary="Liveness Probe",
    description="Verificação simples se a aplicação está rodando (para Kubernetes)"
)
async def liveness_probe() -> LivenessProbeSchema:
    """
    Endpoint de liveness probe para Kubernetes.
    
    Verifica apenas se a aplicação está rodando,
    sem verificar dependências externas.
    
    Returns:
        Status básico da aplicação
    """
    return LivenessProbeSchema(
        status=HealthStatus.HEALTHY,
        timestamp=datetime.now(timezone.utc),
        uptime_seconds=time.time() - START_TIME
    )


@router.get(
    "/readiness",
    response_model=ReadinessProbeSchema,
    status_code=status.HTTP_200_OK,
    summary="Readiness Probe",
    description="Verifica se a aplicação está pronta para receber requisições"
)
async def readiness_probe(request: Request) -> ReadinessProbeSchema:
    """
    Endpoint de readiness probe para Kubernetes.
    
    Verifica se a aplicação está pronta para receber tráfego,
    incluindo verificação de dependências críticas.
    
    Returns:
        Status de prontidão da aplicação
    """
    try:
        # Verificar banco de dados
        db_ready = await _is_database_ready(request)
        dependencies_ready = True
        
        ready_for_requests = db_ready and dependencies_ready
        
        overall_status = HealthStatus.HEALTHY if ready_for_requests else HealthStatus.UNHEALTHY
        
        readiness = ReadinessProbeSchema(
            status=overall_status,
            timestamp=datetime.now(timezone.utc),
            database_ready=db_ready,
            dependencies_ready=dependencies_ready,
            ready_for_requests=ready_for_requests
        )
        
        if not ready_for_requests:
            return JSONResponse(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                content=readiness.model_dump()
            )
        
        return readiness
        
    except Exception:
        # Em caso de erro, não está pronto
        readiness = ReadinessProbeSchema(
            status=HealthStatus.UNHEALTHY,
            timestamp=datetime.now(timezone.utc),
            database_ready=False,
            dependencies_ready=False,
            ready_for_requests=False
        )
        
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content=readiness.model_dump()
        )


@router.get(
    "/metrics",
    response_model=MetricsSchema,
    status_code=status.HTTP_200_OK,
    summary="Métricas da Aplicação",
    description="Retorna métricas básicas de performance e uso da aplicação"
)
async def get_metrics(request: Request) -> MetricsSchema:
    """Return metrics collected by the request middleware and current process."""
    try:
        import psutil

        collected = getattr(request.app.state, "request_metrics", {})
        requests_total = collected.get("total_requests", 0)
        uptime_seconds = max(time.time() - START_TIME, 1)
        return MetricsSchema(
            requests_total=requests_total,
            requests_per_second=requests_total / uptime_seconds,
            average_response_time_ms=(
                collected.get("total_processing_time", 0.0) * 1000 / requests_total
                if requests_total else 0.0
            ),
            error_rate_percent=(
                collected.get("total_errors", 0) * 100 / requests_total
                if requests_total else 0.0
            ),
            active_connections=0,
            memory_usage_mb=psutil.Process().memory_info().rss / (1024 * 1024),
            cpu_usage_percent=psutil.cpu_percent(interval=0),
            timestamp=datetime.now(timezone.utc),
        )
    except Exception:
        return MetricsSchema(
            requests_total=0,
            requests_per_second=0.0,
            average_response_time_ms=0.0,
            error_rate_percent=0.0,
            active_connections=0,
            memory_usage_mb=0.0,
            cpu_usage_percent=0.0,
            timestamp=datetime.now(timezone.utc),
        )
@router.get(
    "/version",
    status_code=status.HTTP_200_OK,
    summary="Informações de Versão",
    description="Retorna informações de versão da aplicação"
)
async def get_version(request: Request) -> Dict[str, Any]:
    """
    Endpoint para informações de versão.
    
    Returns:
        Informações sobre versão e build da aplicação
    """
    settings = getattr(request.app.state, "settings", None) or get_settings()
    return {
        "name": "Microserviço de Cadastro de Funcionários",
        "version": "1.0.0",
        "description": "API para gerenciamento de funcionários da TechNovaMBA Solutions",
        "environment": settings.ENVIRONMENT,
        "build_date": os.getenv("BUILD_DATE", "unknown"),
        "git_commit": os.getenv("GIT_COMMIT", "unknown"),
        "python_version": "3.11+",
        "fastapi_version": "0.104+",
        "uptime_seconds": time.time() - START_TIME,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

async def _check_database_health(request: Request) -> DatabaseHealthSchema:
    """
    Verifica saúde do banco de dados MongoDB.
    
    Returns:
        Schema com status do banco
    """
    start_time = time.time()
    
    try:
        infrastructure = getattr(request.app.state, "mongo", None)
        if infrastructure is None:
            raise RuntimeError("MongoDB não foi inicializado")
        db_manager = infrastructure.get_database_manager()
        health = await db_manager.health_check()
        response_time = (time.time() - start_time) * 1000
        status_value = HealthStatus.HEALTHY if health["status"] == "healthy" else HealthStatus.UNHEALTHY
        return DatabaseHealthSchema(
            status=status_value,
            message="Conectividade com MongoDB verificada" if status_value == HealthStatus.HEALTHY else "MongoDB indisponível",
            response_time_ms=response_time,
            last_check=datetime.now(timezone.utc),
            details={key: value for key, value in health.items() if key not in {"status", "error"}},
        )
        
    except Exception as e:
        response_time = (time.time() - start_time) * 1000
        
        return DatabaseHealthSchema(
            status=HealthStatus.UNHEALTHY,
            message=f"Erro na conexão com MongoDB: {str(e)}",
            response_time_ms=response_time,
            last_check=datetime.now(timezone.utc)
        )


async def _is_database_ready(request: Request) -> bool:
    """
    Verifica se o banco de dados está pronto para receber conexões.
    
    Returns:
        True se o banco estiver pronto
    """
    try:
        infrastructure = getattr(request.app.state, "mongo", None)
        if infrastructure is None:
            return False
        await infrastructure.get_database_manager().database.command("ping")
        return True
        
    except Exception:
        return False


async def _get_application_metrics() -> Dict[str, Any]:
    """
    Coleta métricas internas da aplicação.
    
    Returns:
        Dict com métricas coletadas
    """
    try:
        import psutil
        
        return {
            "memory_usage_mb": psutil.virtual_memory().used / (1024 * 1024),
            "memory_percent": psutil.virtual_memory().percent,
            "cpu_percent": psutil.cpu_percent(interval=0.1),
            "disk_usage_percent": psutil.disk_usage("/").percent,
            "network_io": dict(psutil.net_io_counters()._asdict()) if psutil.net_io_counters() else {},
            "process_count": len(psutil.pids()),
            "uptime": time.time() - START_TIME
        }
        
    except Exception:
        return {
            "memory_usage_mb": 0,
            "memory_percent": 0,
            "cpu_percent": 0,
            "uptime": time.time() - START_TIME
        }


# ==========================================
# ENDPOINTS ADMINISTRATIVOS
# ==========================================

@router.get(
    "/deep",
    status_code=status.HTTP_200_OK,
    summary="Health Check Profundo",
    description="Verificação detalhada de todos os componentes (uso administrativo)"
)
async def deep_health_check(request: Request) -> Dict[str, Any]:
    """
    Health check profundo para diagnósticos.
    
    Inclui informações detalhadas sobre todos os componentes
    e dependências da aplicação.
    
    Returns:
        Informações detalhadas de saúde
    """
    try:
        # Coletar informações de todos os componentes
        app_metrics = await _get_application_metrics()
        db_health = await _check_database_health(request)
        
        return {
            "overall_status": "healthy",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "uptime_seconds": time.time() - START_TIME,
            "application": {
                "status": "healthy",
                "version": "1.0.0",
                "environment": (getattr(request.app.state, "settings", None) or get_settings()).ENVIRONMENT,
                "metrics": app_metrics
            },
            "database": db_health.model_dump(),
            "dependencies": {
                "mongodb": db_health.status.value,
            },
            "system_info": {
                "python_version": "3.11+",
                "platform": platform.system(),
                "architecture": platform.machine()
            }
        }
        
    except Exception as e:
        return {
            "overall_status": "unhealthy",
            "error": str(e),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "uptime_seconds": time.time() - START_TIME
        }
