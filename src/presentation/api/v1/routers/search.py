"""Search endpoints."""

from typing import Annotated
from fastapi import APIRouter, HTTPException, Depends

from ..models.search_models import SearchRequest, SearchResponse, SearchResult
from ..dependencies import get_search_documents_use_case
from .....use_cases.search_documents import SearchDocumentsUseCase
from .....infrastructure.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/search")


@router.post("", response_model=SearchResponse)
async def search_documents(
    request: SearchRequest,
    use_case: Annotated[SearchDocumentsUseCase, Depends(get_search_documents_use_case)],
):
    """
    Search for similar document chunks using semantic search.

    This endpoint:
    1. Receives search query
    2. Delegates to SearchDocumentsUseCase
    3. Returns formatted results

    Args:
        request: Search request with query text and result limit
        use_case: SearchDocuments use case (injected)

    Returns:
        SearchResponse with matching chunks and similarity scores

    Raises:
        HTTPException: If search fails
    """
    logger.info(
        f"POST /search - Query: '{request.query[:50]}...', limit: {request.limit}"
    )

    try:
        # Execute the search use case
        results = await use_case.execute(query=request.query, limit=request.limit)

        # Format results as DTOs
        search_results = [
            SearchResult(
                chunk_content=chunk.content,
                document_id=str(chunk.document_id),
                position=chunk.position,
                similarity_score=score,
            )
            for chunk, score in results
        ]

        response = SearchResponse(
            results=search_results, total_results=len(search_results)
        )
        logger.info(
            f"Search completed successfully: {len(search_results)} results returned"
        )
        return response

    except ValueError as e:
        logger.warning(f"Validation error in search: {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error during search: {str(e)}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")
