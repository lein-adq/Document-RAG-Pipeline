"""
RAG Document Pipeline - FastAPI Application

This is the main entry point for the RAG (Retrieval-Augmented Generation)
document processing pipeline. It provides REST API endpoints for:
- Uploading and processing documents
- Searching for similar content using vector embeddings

Architecture: Hexagonal (Ports & Adapters) with clean presentation layer separation.
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI

from .config import AppConfig
from .dependencies import DependencyContainer
from .infrastructure.logging import LoggerConfig, get_logger
from .presentation.api.v1 import api_router
from .presentation.api.v1 import dependencies as api_dependencies

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle.

    Sets up database connections on startup and cleans up on shutdown.
    """
    # Startup: Load config and initialize dependencies
    config = AppConfig.from_env()

    # Initialize logging first
    LoggerConfig.setup(
        level=config.logging.level,
        log_file=config.logging.log_file,
        enable_debug=config.logging.enable_debug,
    )
    logger.info("Starting RAG Document Pipeline application")
    logger.info(f"Embedding provider: {config.embedding.provider.value}")
    logger.info(f"Embedding model: {config.embedding.model}")
    logger.info(
        f"Database: {config.database.host}:{config.database.port}/{config.database.database}"
    )

    container = DependencyContainer(config)

    # Initialize connection pool
    logger.info("Initializing database connection pool")
    await container.get_connection_pool()
    logger.info("Database connection pool initialized successfully")

    # Set container for API dependencies
    api_dependencies.set_container(container)

    yield

    # Shutdown: Close connections
    logger.info("Shutting down application, closing connections")
    await container.close()
    logger.info("Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="RAG Document Pipeline",
    description="API for uploading documents and performing semantic search using vector embeddings",
    version="0.1.0",
    lifespan=lifespan,
)

# Include API v1 router
app.include_router(api_router)
