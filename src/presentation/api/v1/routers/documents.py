"""Document management endpoints."""

from typing import Annotated
from uuid import UUID
from pathlib import Path
from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Form

from ..models.document_models import (
    DocumentUploadRequest,
    DocumentUploadResponse,
    DocumentResponse,
)
from ..mappers.document_mapper import DocumentMapper
from ..dependencies import (
    get_save_document_use_case,
    get_document_repository,
    get_parser_service,
)
from .....use_cases.save_document import SaveDocumentUseCase
from .....ports.repositories.document_repository import DocumentRepository
from .....adapters.services.composite_parser_service import CompositeParserService
from .....infrastructure.logging import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/documents")


@router.post("", response_model=DocumentUploadResponse, status_code=201)
async def upload_document(
    request: DocumentUploadRequest,
    use_case: Annotated[SaveDocumentUseCase, Depends(get_save_document_use_case)],
    repository: Annotated[DocumentRepository, Depends(get_document_repository)],
):
    """
    Upload and process a document.

    This endpoint:
    1. Receives document metadata and content
    2. Chunks the content into smaller pieces
    3. Generates embeddings for each chunk
    4. Stores everything in the database

    Args:
        request: Document upload request with name, description, and content
        use_case: SaveDocument use case (injected)
        repository: Document repository (injected)

    Returns:
        DocumentUploadResponse with the document ID and chunk count

    Raises:
        HTTPException: If document processing fails
    """
    logger.info(f"POST /documents - Uploading document: '{request.name}'")

    try:
        # Execute the workflow
        document_id = await use_case.execute(
            name=request.name,
            description=request.description,
            content=request.content,
            file_type=request.file_type,
        )
        logger.info(f"Document uploaded successfully: {document_id}")

        # Get document to retrieve total_chunks
        document = await repository.find_by_id(document_id)

        response = DocumentUploadResponse(
            document_id=str(document_id),
            total_chunks=document.total_chunks if document else 0,
            message="Document successfully processed and saved",
        )
        logger.info(
            f"Returning response for document {document_id}: {response.total_chunks} chunks"
        )
        return response

    except ValueError as e:
        logger.warning(
            f"Validation error uploading document '{request.name}': {str(e)}"
        )
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(
            f"Error uploading document '{request.name}': {str(e)}", exc_info=True
        )
        raise HTTPException(
            status_code=500, detail=f"Failed to process document: {str(e)}"
        )


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    repository: Annotated[DocumentRepository, Depends(get_document_repository)],
):
    """
    Retrieve a document by ID.

    Args:
        document_id: The UUID of the document
        repository: Document repository (injected)

    Returns:
        Document metadata

    Raises:
        HTTPException: If document not found
    """
    logger.info(f"GET /documents/{document_id}")

    try:
        document = await repository.find_by_id(document_id)

        if not document:
            logger.warning(f"Document {document_id} not found")
            raise HTTPException(status_code=404, detail="Document not found")

        # Use mapper to convert domain entity to DTO
        response = DocumentMapper.to_response(document)
        logger.info(f"Retrieved document {document_id}: '{document.name}'")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(
            f"Error retrieving document {document_id}: {str(e)}", exc_info=True
        )
        raise HTTPException(
            status_code=500, detail=f"Failed to retrieve document: {str(e)}"
        )


@router.post("/upload", response_model=DocumentUploadResponse, status_code=201)
async def upload_document_file(
    file: Annotated[UploadFile, File(...)],
    name: Annotated[str, Form(...)],
    description: Annotated[str, Form(...)],
    use_case: Annotated[SaveDocumentUseCase, Depends(get_save_document_use_case)],
    repository: Annotated[DocumentRepository, Depends(get_document_repository)],
    parser: Annotated[CompositeParserService, Depends(get_parser_service)],
):
    """
    Upload and process a document file (PDF, TXT, etc.).

    This endpoint:
    1. Receives a file upload (multipart/form-data)
    2. Parses the file to extract text content
    3. Chunks the content into smaller pieces
    4. Generates embeddings for each chunk
    5. Stores everything in the database

    Supported file types:
    - PDF (.pdf)
    - Plain text (.txt, .md, .markdown)

    Args:
        file: Uploaded file
        name: Document name/title
        description: Brief description
        use_case: SaveDocument use case (injected)
        repository: Document repository (injected)
        parser: Document parser service (injected)

    Returns:
        DocumentUploadResponse with the document ID and chunk count

    Raises:
        HTTPException: If file processing fails
    """
    logger.info(
        f"POST /documents/upload - Uploading file: '{file.filename}', name: '{name}'"
    )

    if not file.filename:
        logger.warning("File upload attempt without filename")
        raise HTTPException(status_code=400, detail="Filename is required")

    # Validate file type
    if not parser.supports_file_type(file.filename):
        supported = ", ".join(parser.get_supported_extensions())
        logger.warning(f"Unsupported file type: {file.filename}")
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Supported types: {supported}",
        )

    try:
        # Read file content
        logger.debug(f"Reading file content: {file.filename}")
        file_content = await file.read()

        if not file_content:
            logger.warning(f"Empty file uploaded: {file.filename}")
            raise HTTPException(status_code=400, detail="File is empty")

        logger.info(
            f"File read successfully: {file.filename}, size: {len(file_content)} bytes"
        )

        # Parse the file to extract text
        logger.info(f"Parsing file: {file.filename}")
        content = await parser.parse(file_content, file.filename)
        logger.info(f"File parsed successfully, extracted {len(content)} characters")

        # Determine file type from extension
        file_type = Path(file.filename).suffix.lstrip(".")

        # Execute the workflow
        document_id = await use_case.execute(
            name=name,
            description=description,
            content=content,
            file_type=file_type,
        )
        logger.info(
            f"File '{file.filename}' processed successfully: document_id={document_id}"
        )

        # Get document to retrieve total_chunks
        document = await repository.find_by_id(document_id)

        response = DocumentUploadResponse(
            document_id=str(document_id),
            total_chunks=document.total_chunks if document else 0,
            message=f"File '{file.filename}' successfully processed and saved",
        )
        logger.info(
            f"Returning response for file upload: {response.total_chunks} chunks"
        )
        return response

    except ValueError as e:
        logger.warning(f"Validation error processing file '{file.filename}': {str(e)}")
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(
            f"Error processing file '{file.filename}': {str(e)}", exc_info=True
        )
        raise HTTPException(status_code=500, detail=f"Failed to process file: {str(e)}")
