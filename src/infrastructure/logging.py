"""
Logging configuration for the RAG document pipeline.

Provides structured logging with appropriate levels across all layers
of the application following clean architecture principles.
"""

import logging
import sys
from typing import Optional
from pathlib import Path


class LoggerConfig:
    """
    Centralized logging configuration.

    Provides a consistent logging setup across the application with:
    - Structured formatting showing module context
    - Appropriate log levels
    - Console output for development
    - Optional file output
    """

    _initialized = False
    _log_level = logging.INFO

    @classmethod
    def setup(
        cls,
        level: int = logging.INFO,
        log_file: Optional[Path] = None,
        enable_debug: bool = False,
    ) -> None:
        """
        Configure logging for the application.

        Args:
            level: Base logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            log_file: Optional file path for log output
            enable_debug: If True, sets level to DEBUG and adds more detail
        """
        if cls._initialized:
            return

        # Set log level
        cls._log_level = logging.DEBUG if enable_debug else level

        # Create formatter with clear, informative format
        formatter = logging.Formatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        # Console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(cls._log_level)
        console_handler.setFormatter(formatter)

        # Configure root logger
        root_logger = logging.getLogger()
        root_logger.setLevel(cls._log_level)
        root_logger.addHandler(console_handler)

        # Optional file handler
        if log_file:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(cls._log_level)
            file_handler.setFormatter(formatter)
            root_logger.addHandler(file_handler)

        # Reduce noise from third-party libraries
        logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
        logging.getLogger("httpx").setLevel(logging.WARNING)
        logging.getLogger("httpcore").setLevel(logging.WARNING)

        cls._initialized = True

    @classmethod
    def get_logger(cls, name: str) -> logging.Logger:
        """
        Get a logger for a specific module.

        Args:
            name: Usually __name__ of the calling module

        Returns:
            Configured logger instance
        """
        if not cls._initialized:
            cls.setup()

        return logging.getLogger(name)


def get_logger(name: str) -> logging.Logger:
    """
    Convenience function to get a logger.

    Usage:
        from src.infrastructure.logging import get_logger
        logger = get_logger(__name__)

    Args:
        name: Module name (usually __name__)

    Returns:
        Configured logger instance
    """
    return LoggerConfig.get_logger(name)
