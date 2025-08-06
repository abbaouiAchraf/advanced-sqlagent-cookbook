import os
from pydantic import Field
from pydantic_settings import BaseSettings
from typing import Optional, List


class Settings(BaseSettings):
    """Application settings with environment variable support"""
    
    # Database Configuration
    database_url: str = Field(default="sqlite:///./sql_agent.db", description="Database connection URL")
    
    # Azure OpenAI Configuration
    azure_openai_endpoint: str = Field(description="Azure OpenAI service endpoint")
    azure_openai_api_key: str = Field(description="Azure OpenAI API key")
    azure_openai_deployment_name: str = Field(description="Azure OpenAI model deployment name")
    azure_openai_api_version: str = Field(default="2024-06-01", description="Azure OpenAI API version")
    
    # Agent Configuration
    max_retries: int = Field(default=5, description="Maximum number of retries for agent operations")
    default_limit: int = Field(default=100, description="Default row limit for SQL queries")
    query_timeout: int = Field(default=30, description="Query timeout in seconds")
    
    # Security Configuration
    enable_safety_checks: bool = Field(default=True, description="Enable SQL safety validation")
    allowed_operations: List[str] = Field(default=["SELECT"], description="Allowed SQL operations")
    block_dangerous_patterns: bool = Field(default=True, description="Block potentially dangerous SQL patterns")
    
    # Logging Configuration
    log_level: str = Field(default="INFO", description="Logging level")
    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Log message format"
    )
    log_file: Optional[str] = Field(default=None, description="Log file path (if None, logs to console)")
    
    # Performance Configuration
    connection_pool_size: int = Field(default=5, description="Database connection pool size")
    max_overflow: int = Field(default=10, description="Maximum overflow connections")
    pool_timeout: int = Field(default=30, description="Connection pool timeout")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


settings = Settings()