"""Health check endpoints."""
from datetime import datetime
from typing import Dict

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class HealthResponse(BaseModel):
    """Health check response model."""
    status: str
    timestamp: str
    environment: str


@router.get("", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Basic health check endpoint."""
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        environment="dev",  # TODO: Load from settings
    )


@router.get("/ready", response_model=Dict[str, str])
async def readiness_check() -> Dict[str, str]:
    """Readiness check endpoint for container orchestration."""
    # TODO: Add checks for database, storage, and external dependencies
    return {"status": "ready"}


@router.get("/live", response_model=Dict[str, str])
async def liveness_check() -> Dict[str, str]:
    """Liveness check endpoint for container orchestration."""
    return {"status": "alive"}
