"""PDF document parser using pymupdf4llm."""

from pathlib import Path
import pymupdf4llm
import pymupdf as fitz
from ...ports.services.document_parser_service import DocumentParserService


class PDFParserService(DocumentParserService):
    """
    PDF parser using pymupdf4llm for LLM-optimized text extraction.

    This parser uses pymupdf4llm which extracts text from PDFs in a format
    optimized for Large Language Models, preserving structure and formatting.

    Features:
    - Preserves document structure (headings, paragraphs)
    - Handles multi-column layouts
    - Extracts tables in readable format
    - Optimized for RAG pipelines
    """

    def __init__(self):
        """Initialize the PDF parser."""
        self._supported_extensions = [".pdf"]

    async def parse(self, file_content: bytes, filename: str) -> str:
        """
        Parse a PDF file and extract text content.

        Uses pymupdf4llm which provides LLM-optimized text extraction.

        Args:
            file_content: Binary content of the PDF file
            filename: Name of the file

        Returns:
            Extracted text content optimized for LLM processing

        Raises:
            ValueError: If file is not a PDF or is corrupted
            Exception: If parsing fails
        """
        if not self.supports_file_type(filename):
            raise ValueError(f"Unsupported file type. Expected PDF, got: {filename}")

        try:
            # Open PDF from bytes using PyMuPDF (fitz)
            # fitz.open() can open from bytes using stream parameter
            pdf_document = fitz.open(stream=file_content, filetype="pdf")

            # Extract text using pymupdf4llm
            # This returns markdown-formatted text optimized for LLMs
            text = pymupdf4llm.to_markdown(pdf_document)

            # Close the document
            pdf_document.close()

            if not text or not text.strip():
                raise ValueError(
                    "PDF appears to be empty or contains no extractable text"
                )

            return text

        except ValueError:
            # Re-raise validation errors as-is
            raise
        except Exception as e:
            raise Exception(f"Failed to parse PDF: {str(e)}")

    def supports_file_type(self, filename: str) -> bool:
        """
        Check if this parser supports the given file type.

        Args:
            filename: Name of the file

        Returns:
            True if file extension is .pdf
        """
        return Path(filename).suffix.lower() in self._supported_extensions

    def get_supported_extensions(self) -> list[str]:
        """
        Get list of supported file extensions.

        Returns:
            List containing ['.pdf']
        """
        return self._supported_extensions.copy()
