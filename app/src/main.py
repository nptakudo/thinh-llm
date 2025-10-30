"""Main FastAPI application for Customer Support Chatbot."""
import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentation
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

from .config import Settings
from .logging_config import setup_logging
from .routes import health, chat

# Initialize settings
settings = Settings()

# Setup structured logging
setup_logging(settings.LOG_LEVEL)
logger = structlog.get_logger(__name__)


def setup_telemetry() -> None:
    """Configure OpenTelemetry tracing."""
    resource = Resource.create({"service.name": "chatbot-api"})
    
    provider = TracerProvider(resource=resource)
    
    # Configure OTLP exporter if Application Insights connection string is available
    if settings.APPLICATIONINSIGHTS_CONNECTION_STRING:
        otlp_exporter = OTLPSpanExporter()
        processor = BatchSpanProcessor(otlp_exporter)
        provider.add_span_processor(processor)
    
    trace.set_tracer_provider(provider)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifespan handler."""
    logger.info("starting_application", environment=settings.ENVIRONMENT)
    
    # Initialize telemetry
    setup_telemetry()
    
    yield
    
    logger.info("shutting_down_application", environment=settings.ENVIRONMENT)


# Create FastAPI application
app = FastAPI(
    title="Customer Support Chatbot API",
    description="LangGraph-powered customer support chatbot MVP",
    version="0.1.0",
    lifespan=lifespan,
)

# Instrument FastAPI with OpenTelemetry
FastAPIInstrumentation.instrument_app(app)

# Include routers
app.include_router(health.router, prefix="/health", tags=["health"])
app.include_router(chat.router, prefix="/api/v1", tags=["chat"])


@app.middleware("http")
async def log_requests(request: Request, call_next):
    """Log all HTTP requests with structured logging."""
    logger.info(
        "http_request_received",
        method=request.method,
        path=request.url.path,
        client_host=request.client.host if request.client else None,
    )
    
    response = await call_next(request)
    
    logger.info(
        "http_response_sent",
        method=request.method,
        path=request.url.path,
        status_code=response.status_code,
    )
    
    return response


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions."""
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        method=request.method,
        error=str(exc),
        exc_info=True,
    )
    
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_config=None,  # Use our custom logging
    )
