from uuid import UUID
from ..domain.entities.document import Document
from ..domain.entities.document_embedding import DocumentEmbedding
from ..ports.repositories.document_repository import DocumentRepository
from ..ports.services.chunking_service import ChunkingService
from ..ports.services.embedding_service import EmbeddingService
from ..infrastructure.logging import get_logger

logger = get_logger(__name__)


class SaveDocumentUseCase:
    """
    Use case for saving a document to the RAG pipeline.

    This orchestrates the complete flow:
    1. Receive document metadata and content
    2. Chunk the content into manageable pieces
    3. Generate embeddings for each chunk
    4. Save everything to the database

    Following the hexagonal architecture pattern, this use case depends on
    abstractions (ports) rather than concrete implementations (adapters).
    """

    def __init__(
        self,
        repository: DocumentRepository,
        chunking_service: ChunkingService,
        embedding_service: EmbeddingService,
    ):
        """
        Initialize the use case with its dependencies.

        Args:
            repository: Document repository for persistence
            chunking_service: Service for splitting text into chunks
            embedding_service: Service for generating embeddings
        """
        self._repository = repository
        self._chunking_service = chunking_service
        self._embedding_service = embedding_service

    async def execute(
        self, name: str, description: str, content: str, file_type: str = "text"
    ) -> UUID:
        """
        Execute the save document workflow.

        Args:
            name: The name/title of the document
            description: A brief description of the document
            content: The full text content
            file_type: The type of file (e.g., 'text', 'pdf', 'docx')

        Returns:
            The UUID of the saved document

        Raises:
            ValueError: If content is empty
            Exception: If any step in the pipeline fails
        """
        logger.info(
            f"Starting document save workflow: name='{name}', file_type='{file_type}'"
        )

        if not content or not content.strip():
            logger.error(f"Document content is empty for document '{name}'")
            raise ValueError("Document content cannot be empty")

        # Step 1: Create document entity
        document = Document(
            name=name, description=description, content=content, file_type=file_type
        )
        logger.info(f"Created document entity with ID: {document.id}")

        # Step 2: Chunk the content
        logger.debug(
            f"Chunking content for document {document.id}, content length: {len(content)}"
        )
        chunks = self._chunking_service.chunk_text(content, document.id)
        document.total_chunks = len(chunks)
        logger.info(f"Document {document.id} chunked into {len(chunks)} chunks")

        if not chunks:
            logger.error(
                f"Chunking service returned no chunks for document {document.id}"
            )
            raise ValueError("Chunking service returned no chunks")

        # Step 3: Generate embeddings for each chunk
        logger.info(f"Generating embeddings for {len(chunks)} chunks")
        embeddings: list[DocumentEmbedding] = []

        for idx, chunk in enumerate(chunks, 1):
            logger.debug(
                f"Generating embedding for chunk {idx}/{len(chunks)} (chunk_id: {chunk.id})"
            )
            # Generate embedding vector
            embedding_vector = await self._embedding_service.generate_embedding(
                chunk.content
            )

            # Create embedding entity
            embedding = DocumentEmbedding(
                chunk_id=chunk.id,
                embedding=embedding_vector,
                model_name=self._embedding_service.get_model_name(),
                dimension=self._embedding_service.get_dimension(),
            )
            embeddings.append(embedding)

        logger.info(f"Generated {len(embeddings)} embeddings successfully")

        # Step 4: Save everything to the database atomically
        logger.info(
            f"Persisting document {document.id} with chunks and embeddings to database"
        )
        document_id = await self._repository.save(
            document=document, chunks=chunks, embeddings=embeddings
        )
        logger.info(
            f"Document {document_id} saved successfully with {len(chunks)} chunks"
        )

        return document_id
