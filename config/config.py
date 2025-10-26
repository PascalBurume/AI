"""
Configuration management for the data warehouse system.
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""

    # Database settings
    database_url: str = "postgresql://user:password@localhost:5432/datawarehouse"
    dw_database_url: str = "duckdb:///data_warehouse.db"

    # AI settings
    anthropic_api_key: str = ""
    openai_api_key: str = ""

    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # ETL settings
    etl_batch_size: int = 10000
    etl_log_level: str = "INFO"

    # Data Warehouse settings
    dw_schema: str = "star"
    dw_refresh_interval: int = 3600

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
