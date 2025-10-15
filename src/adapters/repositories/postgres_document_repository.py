from uuid import UUID
from typing import Optional
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool
from ...ports.repositories.document_repository import DocumentRepository
from ...domain.entities.document import Document
from ...domain.entities.document_chunk import DocumentChunk
from ...domain.entities.document_embedding import DocumentEmbedding
from ...infrastructure.logging import get_logger

logger = get_logger(__name__)


class PostgresDocumentRepository(DocumentRepository):
    """
    PostgreSQL implementation of the DocumentRepository using pgvector.

    This adapter manages the persistence of documents, chunks, and embeddings
    in a PostgreSQL database with the pgvector extension.
    """

    def __init__(self, connection_pool: AsyncConnectionPool):
        """
        Initialize the repository with a connection pool.

        Args:
            connection_pool: AsyncConnectionPool from psycopg
        """
        self._pool = connection_pool

    async def save(
        self,
        document: Document,
        chunks: list[DocumentChunk],
        embeddings: list[DocumentEmbedding],
    ) -> UUID:
        """
        Save a document with its chunks and embeddings atomically.

        Uses a transaction to ensure all-or-nothing persistence.

        Args:
            document: The document entity
            chunks: List of document chunks
            embeddings: List of embeddings for the chunks

        Returns:
            The UUID of the saved document
        """
        logger.debug(
            f"Saving document {document.id} with {len(chunks)} chunks and {len(embeddings)} embeddings"
        )

        try:
            async with self._pool.connection() as conn:
                async with conn.transaction():
                    # 1. Insert document
                    logger.debug(f"Inserting document record for {document.id}")
                    await conn.execute(
                        """
                        INSERT INTO documents (id, name, description, content, file_type, upload_date, total_chunks)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            str(document.id),
                            document.name,
                            document.description,
                            document.content,
                            document.file_type,
                            document.upload_date,
                            document.total_chunks,
                        ),
                    )

                    # 2. Insert chunks
                    if chunks:
                        logger.debug(f"Inserting {len(chunks)} chunks")
                        chunk_data = [
                            (
                                str(chunk.id),
                                str(chunk.document_id),
                                chunk.content,
                                chunk.position,
                                chunk.token_count,
                            )
                            for chunk in chunks
                        ]

                        async with conn.cursor() as cur:
                            await cur.executemany(
                                """
                                INSERT INTO document_chunks (id, document_id, content, position, token_count)
                                VALUES (%s, %s, %s, %s, %s)
                                """,
                                chunk_data,
                            )

                    # 3. Insert embeddings
                    if embeddings:
                        logger.debug(f"Inserting {len(embeddings)} embeddings")
                        embedding_data = [
                            (
                                str(emb.id),
                                str(emb.chunk_id),
                                emb.embedding,  # pgvector handles list[float] automatically
                                emb.model_name,
                                emb.dimension,
                            )
                            for emb in embeddings
                        ]

                        async with conn.cursor() as cur:
                            await cur.executemany(
                                """
                                INSERT INTO document_embeddings (id, chunk_id, embedding, model_name, dimension)
                                VALUES (%s, %s, %s, %s, %s)
                                """,
                                embedding_data,
                            )

            logger.info(f"Successfully persisted document {document.id} to database")
            return document.id

        except Exception as e:
            logger.error(
                f"Failed to save document {document.id} to database: {str(e)}",
                exc_info=True,
            )
            raise

    async def find_by_id(self, document_id: UUID) -> Optional[Document]:
        """
        Retrieve a document by its ID.

        Args:
            document_id: The UUID of the document

        Returns:
            The Document entity or None if not found
        """
        logger.debug(f"Finding document by ID: {document_id}")

        try:
            async with self._pool.connection() as conn:
                async with conn.cursor(row_factory=dict_row) as cur:
                    await cur.execute(
                        """
                        SELECT id, name, description, content, file_type, upload_date, total_chunks
                        FROM documents
                        WHERE id = %s
                        """,
                        (str(document_id),),
                    )
                    row = await cur.fetchone()

                    if not row:
                        logger.debug(f"Document {document_id} not found")
                        return None

                    logger.debug(f"Document {document_id} found: '{row['name']}'")
                    # row["id"] is already a UUID object from PostgreSQL, no need to convert
                    doc_id = (
                        row["id"] if isinstance(row["id"], UUID) else UUID(row["id"])
                    )
                    return Document(
                        id=doc_id,
                        name=row["name"],
                        description=row["description"],
                        content=row["content"],
                        file_type=row["file_type"],
                        upload_date=row["upload_date"],
                        total_chunks=row["total_chunks"],
                    )
        except Exception as e:
            logger.error(
                f"Error finding document {document_id}: {str(e)}", exc_info=True
            )
            raise

    async def search_by_similarity(
        self, query_embedding: list[float], limit: int = 10
    ) -> list[tuple[DocumentChunk, float]]:
        """
        Search for similar document chunks using cosine similarity.

        Uses pgvector's cosine distance operator (<=>).
        Lower distance = higher similarity.

        Args:
            query_embedding: The embedding vector to search with
            limit: Maximum number of results to return

        Returns:
            List of tuples containing (chunk, similarity_score)
            Sorted by similarity score in descending order
        """
        logger.debug(
            f"Searching for similar chunks, embedding dimension: {len(query_embedding)}, limit: {limit}"
        )

        try:
            async with self._pool.connection() as conn:
                async with conn.cursor(row_factory=dict_row) as cur:
                    await cur.execute(
                        """
                        SELECT 
                            c.id,
                            c.document_id,
                            c.content,
                            c.position,
                            c.token_count,
                            1 - (e.embedding <=> %s::vector) as similarity
                        FROM document_chunks c
                        INNER JOIN document_embeddings e ON c.id = e.chunk_id
                        ORDER BY e.embedding <=> %s::vector
                        LIMIT %s
                        """,
                        (query_embedding, query_embedding, limit),
                    )
                    rows = await cur.fetchall()

                    results = []
                    for row in rows:
                        # PostgreSQL returns UUID objects, handle both UUID and string
                        chunk_id = (
                            row["id"]
                            if isinstance(row["id"], UUID)
                            else UUID(row["id"])
                        )
                        doc_id = (
                            row["document_id"]
                            if isinstance(row["document_id"], UUID)
                            else UUID(row["document_id"])
                        )

                        chunk = DocumentChunk(
                            id=chunk_id,
                            document_id=doc_id,
                            content=row["content"],
                            position=row["position"],
                            token_count=row["token_count"],
                        )
                        similarity = float(row["similarity"])
                        results.append((chunk, similarity))

                    logger.info(f"Found {len(results)} similar chunks")
                    return results

        except Exception as e:
            logger.error(f"Error searching for similar chunks: {str(e)}", exc_info=True)
            raise
