"""Composite parser that routes to appropriate parser based on file type."""

from pathlib import Path
from ...ports.services.document_parser_service import DocumentParserService


class CompositeParserService(DocumentParserService):
    """
    Composite parser that routes to the appropriate parser based on file type.

    This implements the Strategy pattern, delegating to specific parsers
    (PDF, DOCX, TXT) based on the file extension.

    Usage:
        parser = CompositeParserService([
            PDFParserService(),
            PlainTextParserService(),
            DOCXParserService(),  # future
        ])
        text = await parser.parse(file_content, "document.pdf")
    """

    def __init__(self, parsers: list[DocumentParserService]):
        """
        Initialize with a list of available parsers.

        Args:
            parsers: List of parser implementations
        """
        self._parsers = parsers

        # Build a map of extension -> parser for fast lookup
        self._extension_map: dict[str, DocumentParserService] = {}
        for parser in parsers:
            for ext in parser.get_supported_extensions():
                self._extension_map[ext.lower()] = parser

    async def parse(self, file_content: bytes, filename: str) -> str:
        """
        Parse a document using the appropriate parser.

        Args:
            file_content: Binary content of the file
            filename: Name of the file (used to determine parser)

        Returns:
            Extracted text content

        Raises:
            ValueError: If file type is not supported
            Exception: If parsing fails
        """
        extension = Path(filename).suffix.lower()

        parser = self._extension_map.get(extension)
        if not parser:
            supported = list(self._extension_map.keys())
            raise ValueError(
                f"Unsupported file type '{extension}'. "
                f"Supported types: {', '.join(supported)}"
            )

        return await parser.parse(file_content, filename)

    def supports_file_type(self, filename: str) -> bool:
        """
        Check if any parser supports the given file type.

        Args:
            filename: Name of the file

        Returns:
            True if any parser can handle the file type
        """
        extension = Path(filename).suffix.lower()
        return extension in self._extension_map

    def get_supported_extensions(self) -> list[str]:
        """
        Get list of all supported file extensions.

        Returns:
            Combined list of extensions from all parsers
        """
        return list(self._extension_map.keys())
