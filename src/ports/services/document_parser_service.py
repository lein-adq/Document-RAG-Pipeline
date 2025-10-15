"""Abstract interface for document parsing services."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO


class DocumentParserService(ABC):
    """
    Abstract interface for parsing documents and extracting text.

    This allows the application to work with different document types
    (PDF, DOCX, TXT, etc.) without coupling to specific parsing libraries.
    """

    @abstractmethod
    async def parse(self, file_content: bytes, filename: str) -> str:
        """
        Parse a document and extract its text content.

        Args:
            file_content: Binary content of the file
            filename: Name of the file (used to determine type)

        Returns:
            Extracted text content

        Raises:
            ValueError: If file type is not supported
            Exception: If parsing fails
        """
        pass

    @abstractmethod
    def supports_file_type(self, filename: str) -> bool:
        """
        Check if this parser supports the given file type.

        Args:
            filename: Name of the file

        Returns:
            True if this parser can handle the file type
        """
        pass

    @abstractmethod
    def get_supported_extensions(self) -> list[str]:
        """
        Get list of supported file extensions.

        Returns:
            List of extensions (e.g., ['.pdf', '.docx'])
        """
        pass
