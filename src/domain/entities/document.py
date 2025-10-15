from uuid import UUID, uuid4
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Document:
    """
    Represents a document in the RAG pipeline.

    Attributes:
        name: The name/title of the document
        description: A brief description of the document
        content: The full text content of the document
        file_type: The type of file (e.g., 'text', 'pdf', 'docx')
        id: Unique identifier for the document
        upload_date: Timestamp when the document was uploaded
        total_chunks: Number of chunks this document was split into
    """

    name: str
    description: str
    content: str
    file_type: str = "text"
    id: UUID = field(default_factory=uuid4)
    upload_date: datetime = field(default_factory=datetime.utcnow)
    total_chunks: int = 0
