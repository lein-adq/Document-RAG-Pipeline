"""Plain text document parser."""

from pathlib import Path
from ...ports.services.document_parser_service import DocumentParserService


class PlainTextParserService(DocumentParserService):
    """
    Parser for plain text files (.txt, .md, etc.).

    Simple parser that handles UTF-8 encoded text files.
    """

    def __init__(self):
        """Initialize the text parser."""
        self._supported_extensions = [".txt", ".md", ".markdown", ".text"]

    async def parse(self, file_content: bytes, filename: str) -> str:
        """
        Parse a plain text file.

        Args:
            file_content: Binary content of the text file
            filename: Name of the file

        Returns:
            Decoded text content

        Raises:
            ValueError: If file type is not supported or decoding fails
        """
        if not self.supports_file_type(filename):
            raise ValueError(
                f"Unsupported file type. Expected {self._supported_extensions}, got: {filename}"
            )

        try:
            # Try UTF-8 first (most common)
            text = file_content.decode("utf-8")
        except UnicodeDecodeError:
            try:
                # Fallback to latin-1
                text = file_content.decode("latin-1")
            except Exception as e:
                raise ValueError(f"Failed to decode text file: {str(e)}")

        if not text.strip():
            raise ValueError("Text file appears to be empty")

        return text

    def supports_file_type(self, filename: str) -> bool:
        """
        Check if this parser supports the given file type.

        Args:
            filename: Name of the file

        Returns:
            True if file extension is supported
        """
        return Path(filename).suffix.lower() in self._supported_extensions

    def get_supported_extensions(self) -> list[str]:
        """
        Get list of supported file extensions.

        Returns:
            List of supported text file extensions
        """
        return self._supported_extensions.copy()
