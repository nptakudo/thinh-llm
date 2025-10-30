"""
Customer Support Chatbot API - Main FastAPI application
"""
import logging
import structlog
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from opentelemetry import trace
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from azure.monitor.opentelemetry.exporter import AzureMonitorTraceExporter

from .config import settings
from .routers import chat, health
from .graph import chatbot_graph
from .logging_config import configure_logging

# Configure structured logging
configure_logging()
logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan context manager"""
    # Startup
    logger.info("Starting chatbot API", environment=settings.environment)
    
    # Initialize tracing if Application Insights is configured
    if settings.applicationinsights_connection_string:
        tracer_provider = TracerProvider()
        trace.set_tracer_provider(tracer_provider)
        
        exporter = AzureMonitorTraceExporter(
            connection_string=settings.applicationinsights_connection_string
        )
        tracer_provider.add_span_processor(BatchSpanProcessor(exporter))
        logger.info("Application Insights tracing initialized")
    
    yield
    
    # Shutdown
    logger.info("Shutting down chatbot API")


# Create FastAPI application
app = FastAPI(
    title="Customer Support Chatbot API",
    description="LangGraph-powered customer support chatbot MVP",
    version="0.1.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix="/api/v1", tags=["Health"])
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])

# Instrument FastAPI with OpenTelemetry
FastAPIInstrumentor.instrument_app(app)


@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    """Add structured logging for each request"""
    import uuid
    import time
    
    request_id = str(uuid.uuid4())
    
    # Bind request context to logger
    structlog.contextvars.clear_contextvars()
    structlog.contextvars.bind_contextvars(
        request_id=request_id,
        method=request.method,
        path=request.url.path,
    )
    
    start_time = time.time()
    
    try:
        response = await call_next(request)
        latency_ms = (time.time() - start_time) * 1000
        
        logger.info(
            "request_completed",
            status_code=response.status_code,
            latency_ms=round(latency_ms, 2),
        )
        
        response.headers["X-Request-ID"] = request_id
        return response
    except Exception as e:
        latency_ms = (time.time() - start_time) * 1000
        logger.error(
            "request_failed",
            error=str(e),
            error_type=type(e).__name__,
            latency_ms=round(latency_ms, 2),
        )
        raise


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(
        "unhandled_exception",
        error=str(exc),
        error_type=type(exc).__name__,
        path=request.url.path,
    )
    
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": "An unexpected error occurred. Please try again later.",
        },
    )


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "Customer Support Chatbot API",
        "version": "0.1.0",
        "status": "operational",
        "environment": settings.environment,
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.environment == "dev",
        log_config=None,  # Use our custom logging configuration
    )
