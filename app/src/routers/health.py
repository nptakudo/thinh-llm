"""
Health check endpoints
"""
import structlog
from fastapi import APIRouter, Response, status
from pydantic import BaseModel
from typing import Dict

router = APIRouter()
logger = structlog.get_logger(__name__)


class HealthResponse(BaseModel):
    """Health check response model"""
    status: str
    environment: str
    checks: Dict[str, str]


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Basic health check endpoint"""
    from ..config import settings
    
    checks = {
        "api": "healthy",
        # Add more checks as needed (database, storage, etc.)
    }
    
    return HealthResponse(
        status="healthy",
        environment=settings.environment,
        checks=checks,
    )


@router.get("/health/liveness")
async def liveness():
    """Kubernetes liveness probe"""
    return Response(status_code=status.HTTP_200_OK)


@router.get("/health/readiness")
async def readiness():
    """Kubernetes readiness probe"""
    # Add checks for dependencies (database, external services)
    # For now, return OK if the service is running
    return Response(status_code=status.HTTP_200_OK)
