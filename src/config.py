"""
Configuration for the RAG document pipeline.

This module manages application settings including:
- Database connection parameters
- Embedding service selection
- Chunking parameters
"""

from enum import Enum
from dataclasses import dataclass
from typing import Optional
from pathlib import Path
import os
import logging


class EmbeddingProvider(str, Enum):
    """Supported embedding service providers."""

    OPENAI = "openai"
    SENTENCE_TRANSFORMER = "sentence_transformer"


@dataclass
class DatabaseConfig:
    """
    PostgreSQL database configuration.

    Attributes:
        host: Database host
        port: Database port
        database: Database name
        user: Database user
        password: Database password
        min_connections: Minimum number of connections in pool
        max_connections: Maximum number of connections in pool
    """

    host: str = "localhost"
    port: int = 5432
    database: str = "rag_pipeline"
    user: str = "postgres"
    password: str = "postgres"
    min_connections: int = 2
    max_connections: int = 10

    @classmethod
    def from_env(cls) -> "DatabaseConfig":
        """Create configuration from environment variables."""
        return cls(
            host=os.getenv("DB_HOST", "localhost"),
            port=int(os.getenv("DB_PORT", "5432")),
            database=os.getenv("DB_NAME", "rag_pipeline"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", "postgres"),
            min_connections=int(os.getenv("DB_MIN_CONNECTIONS", "2")),
            max_connections=int(os.getenv("DB_MAX_CONNECTIONS", "10")),
        )

    def get_connection_string(self) -> str:
        """Generate PostgreSQL connection string."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"


@dataclass
class ChunkingConfig:
    """
    Text chunking configuration.

    Attributes:
        chunk_size: Target number of tokens per chunk
        overlap: Number of tokens to overlap between chunks
    """

    chunk_size: int = 500
    overlap: int = 50

    @classmethod
    def from_env(cls) -> "ChunkingConfig":
        """Create configuration from environment variables."""
        return cls(
            chunk_size=int(os.getenv("CHUNK_SIZE", "500")),
            overlap=int(os.getenv("CHUNK_OVERLAP", "50")),
        )


@dataclass
class EmbeddingConfig:
    """
    Embedding service configuration.

    Attributes:
        provider: Which embedding provider to use
        model: Model name/identifier
        api_key: API key for external providers (OpenAI, etc.)
    """

    provider: EmbeddingProvider = EmbeddingProvider.SENTENCE_TRANSFORMER
    model: str = "all-MiniLM-L6-v2"
    api_key: Optional[str] = None

    @classmethod
    def from_env(cls) -> "EmbeddingConfig":
        """Create configuration from environment variables."""
        provider_str = os.getenv("EMBEDDING_PROVIDER", "sentence_transformer")
        provider = EmbeddingProvider(provider_str)

        # Default models per provider
        default_models = {
            EmbeddingProvider.OPENAI: "text-embedding-3-small",
            EmbeddingProvider.SENTENCE_TRANSFORMER: "all-MiniLM-L6-v2",
        }

        return cls(
            provider=provider,
            model=os.getenv("EMBEDDING_MODEL", default_models[provider]),
            api_key=os.getenv("OPENAI_API_KEY"),
        )


@dataclass
class LoggingConfig:
    """
    Logging configuration.

    Attributes:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Optional path to log file
        enable_debug: Enable debug mode with more verbose logging
    """

    level: int = logging.INFO
    log_file: Optional[Path] = None
    enable_debug: bool = False

    @classmethod
    def from_env(cls) -> "LoggingConfig":
        """Create configuration from environment variables."""
        # Map string level to logging constant
        level_str = os.getenv("LOG_LEVEL", "INFO").upper()
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR,
            "CRITICAL": logging.CRITICAL,
        }
        level = level_map.get(level_str, logging.INFO)

        # Optional log file path
        log_file_str = os.getenv("LOG_FILE")
        log_file = Path(log_file_str) if log_file_str else None

        # Debug mode
        enable_debug = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes")

        return cls(
            level=level,
            log_file=log_file,
            enable_debug=enable_debug,
        )


@dataclass
class AppConfig:
    """
    Main application configuration.

    Combines all configuration sections.
    """

    database: DatabaseConfig
    chunking: ChunkingConfig
    embedding: EmbeddingConfig
    logging: LoggingConfig

    @classmethod
    def from_env(cls) -> "AppConfig":
        """Load all configuration from environment variables."""
        return cls(
            database=DatabaseConfig.from_env(),
            chunking=ChunkingConfig.from_env(),
            embedding=EmbeddingConfig.from_env(),
            logging=LoggingConfig.from_env(),
        )

    @classmethod
    def default(cls) -> "AppConfig":
        """Get default configuration."""
        return cls(
            database=DatabaseConfig(),
            chunking=ChunkingConfig(),
            embedding=EmbeddingConfig(),
            logging=LoggingConfig(),
        )
