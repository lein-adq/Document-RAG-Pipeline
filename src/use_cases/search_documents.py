"""Use case for searching documents by semantic similarity."""

from ..domain.entities.document_chunk import DocumentChunk
from ..ports.repositories.document_repository import DocumentRepository
from ..ports.services.embedding_service import EmbeddingService
from ..infrastructure.logging import get_logger

logger = get_logger(__name__)


class SearchDocumentsUseCase:
    """
    Use case for searching documents using semantic similarity.

    This orchestrates the search flow:
    1. Generate embedding for the query text
    2. Search for similar chunks in the database
    3. Return ranked results

    Following the hexagonal architecture pattern, this use case depends on
    abstractions (ports) rather than concrete implementations (adapters).
    """

    def __init__(
        self,
        repository: DocumentRepository,
        embedding_service: EmbeddingService,
    ):
        """
        Initialize the use case with its dependencies.

        Args:
            repository: Document repository for data access
            embedding_service: Service for generating embeddings
        """
        self._repository = repository
        self._embedding_service = embedding_service

    async def execute(
        self, query: str, limit: int = 10
    ) -> list[tuple[DocumentChunk, float]]:
        """
        Execute the search workflow.

        Args:
            query: The search query text
            limit: Maximum number of results to return (default: 10)

        Returns:
            List of tuples containing (DocumentChunk, similarity_score)
            Sorted by similarity score in descending order

        Raises:
            ValueError: If query is empty
            Exception: If any step in the pipeline fails
        """
        logger.info(f"Starting document search: query='{query[:50]}...', limit={limit}")

        if not query or not query.strip():
            logger.error("Empty search query provided")
            raise ValueError("Search query cannot be empty")

        if limit < 1:
            logger.error(f"Invalid limit value: {limit} (must be >= 1)")
            raise ValueError("Limit must be at least 1")

        if limit > 100:
            logger.error(f"Limit value too high: {limit} (max 100)")
            raise ValueError("Limit cannot exceed 100")

        # Step 1: Generate embedding for the query
        logger.debug(f"Generating embedding for query: {len(query)} characters")
        query_embedding = await self._embedding_service.generate_embedding(query)
        logger.debug(f"Query embedding generated: dimension={len(query_embedding)}")

        # Step 2: Search for similar chunks
        logger.info(f"Searching for similar chunks with limit={limit}")
        results = await self._repository.search_by_similarity(
            query_embedding=query_embedding, limit=limit
        )

        if results:
            top_score = results[0][1] if results else 0
            logger.info(
                f"Search completed: found {len(results)} results, top similarity={top_score:.4f}"
            )
        else:
            logger.info("Search completed: no results found")

        # Step 3: Return results (could add post-processing here)
        # Future enhancements:
        # - Filter by document metadata
        # - Re-rank results
        # - Add context from surrounding chunks
        # - Cache results
        return results
