"""
Application configuration using Pydantic settings
"""
from typing import List
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings"""
    
    # Environment
    environment: str = Field(default="dev", description="Environment (dev/prod)")
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="API host")
    api_port: int = Field(default=8000, description="API port")
    
    # CORS
    cors_origins: List[str] = Field(
        default=["*"],
        description="Allowed CORS origins"
    )
    
    # Azure Services
    applicationinsights_connection_string: str = Field(
        default="",
        description="Application Insights connection string"
    )
    
    # Database
    database_url: str = Field(
        default="postgresql://chatbotadmin:password@localhost:5432/chatbot_dev",
        description="PostgreSQL connection string"
    )
    
    # Azure Storage
    storage_connection_string: str = Field(
        default="",
        description="Azure Storage connection string"
    )
    storage_container_docs: str = Field(
        default="knowledge-docs",
        description="Blob container for knowledge documents"
    )
    
    # OpenAI Configuration
    openai_api_key: str = Field(
        default="",
        description="OpenAI API key"
    )
    openai_model: str = Field(
        default="gpt-4",
        description="OpenAI model to use"
    )
    openai_temperature: float = Field(
        default=0.7,
        description="OpenAI temperature parameter"
    )
    
    # LangGraph Configuration
    max_iterations: int = Field(
        default=10,
        description="Maximum LangGraph iterations"
    )
    
    # Logging
    log_level: str = Field(
        default="INFO",
        description="Logging level"
    )
    log_format: str = Field(
        default="json",
        description="Log format (json/console)"
    )
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


# Global settings instance
settings = Settings()
