# Document Parsing Service

This document explains how the RAG pipeline handles different document types (PDF, TXT, etc.) using a **plug-and-play parser architecture**.

## 🎯 Why Document Parsing?

**Problem**: Users want to upload actual files (PDFs, Word docs, etc.), not paste text into JSON requests.

**Solution**: Document parser service that extracts text from various file formats before processing.

## 🏗️ Architecture

```
File Upload (PDF/TXT)
    ↓
1. CompositeParserService (routes based on file type)
    ↓
2. Specific Parser (PDFParserService, PlainTextParserService)
    ↓
3. Extracted Text
    ↓
4. SaveDocumentUseCase (existing flow)
    ↓
5. Chunk → Embed → Save
```

### Hexagonal Architecture Pattern

```
┌─────────────────────────────────────────────┐
│        PRESENTATION LAYER                   │
│  - POST /api/v1/documents/upload            │
│  - Accepts multipart/form-data              │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│        USE CASE LAYER                       │
│  - SaveDocumentUseCase                      │
│  (no changes needed!)                       │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│        PORTS (Interfaces)                   │
│  - DocumentParserService                    │
│    * parse(file_content, filename)          │
│    * supports_file_type(filename)           │
│    * get_supported_extensions()             │
└────────────────┬────────────────────────────┘
                 │
┌────────────────▼────────────────────────────┐
│        ADAPTERS (Implementations)           │
│  - CompositeParserService (Strategy)        │
│  - PDFParserService (pymupdf4llm)           │
│  - PlainTextParserService (UTF-8)           │
│  - DOCXParserService (future)               │
│  - HTMLParserService (future)               │
└─────────────────────────────────────────────┘
```

## 📦 Components

### 1. DocumentParserService (Port)

**Purpose**: Abstract interface for all parsers

```python
class DocumentParserService(ABC):
    @abstractmethod
    async def parse(self, file_content: bytes, filename: str) -> str:
        """Extract text from file."""
        pass

    @abstractmethod
    def supports_file_type(self, filename: str) -> bool:
        """Check if parser supports this file type."""
        pass

    @abstractmethod
    def get_supported_extensions(self) -> list[str]:
        """Get supported file extensions."""
        pass
```

### 2. PDFParserService (Adapter)

**Purpose**: Extract text from PDF files  
**Library**: `pymupdf4llm` - LLM-optimized PDF extraction

**Features**:

- ✅ Preserves document structure (headings, paragraphs)
- ✅ Handles multi-column layouts
- ✅ Extracts tables in readable format
- ✅ Optimized for RAG pipelines
- ✅ Returns markdown-formatted text

**Why pymupdf4llm?**

- Traditional PDF libraries (PyPDF2, pdfplumber) just dump text
- pymupdf4llm structures text for LLMs (preserves hierarchy, formatting)
- Better results for embedding and retrieval

```python
from pymupdf4llm import to_markdown

text = to_markdown(pdf_file)
# Returns structured markdown:
# # Heading 1
# Paragraph text...
# ## Heading 2
# - List item 1
# - List item 2
```

### 3. PlainTextParserService (Adapter)

**Purpose**: Handle plain text files (.txt, .md, etc.)  
**Encoding**: UTF-8 with latin-1 fallback

**Supported**:

- `.txt` - Plain text
- `.md` - Markdown
- `.markdown` - Markdown
- `.text` - Plain text

### 4. CompositeParserService (Strategy Pattern)

**Purpose**: Route to the correct parser based on file extension

**How it works**:

```python
parser = CompositeParserService([
    PDFParserService(),
    PlainTextParserService(),
    DOCXParserService(),  # future
])

# Automatically routes .pdf → PDFParserService
text = await parser.parse(file_content, "document.pdf")

# Automatically routes .txt → PlainTextParserService
text = await parser.parse(file_content, "notes.txt")
```

## 📝 API Usage

### Upload File Endpoint

**Endpoint**: `POST /api/v1/documents/upload`  
**Content-Type**: `multipart/form-data`

```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -F "file=@research_paper.pdf" \
  -F "name=Research Paper" \
  -F "description=Machine learning paper"
```

**Response**:

```json
{
  "document_id": "550e8400-e29b-41d4-a716-446655440000",
  "total_chunks": 15,
  "message": "File 'research_paper.pdf' successfully processed and saved"
}
```

### Supported File Types

| Extension   | Parser                 | Status         |
| ----------- | ---------------------- | -------------- |
| `.pdf`      | PDFParserService       | ✅ Implemented |
| `.txt`      | PlainTextParserService | ✅ Implemented |
| `.md`       | PlainTextParserService | ✅ Implemented |
| `.markdown` | PlainTextParserService | ✅ Implemented |
| `.docx`     | DOCXParserService      | 🔜 Future      |
| `.html`     | HTMLParserService      | 🔜 Future      |
| `.csv`      | CSVParserService       | 🔜 Future      |

## 🔧 Adding New File Types

### Example: Adding DOCX Support

**1. Install library**:

```bash
uv add python-docx
```

**2. Create adapter**:

```python
# src/adapters/services/docx_parser_service.py
from docx import Document
from ...ports.services.document_parser_service import DocumentParserService

class DOCXParserService(DocumentParserService):
    def __init__(self):
        self._supported_extensions = [".docx", ".doc"]

    async def parse(self, file_content: bytes, filename: str) -> str:
        doc = Document(io.BytesIO(file_content))
        text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
        return text

    def supports_file_type(self, filename: str) -> bool:
        return Path(filename).suffix.lower() in self._supported_extensions

    def get_supported_extensions(self) -> list[str]:
        return self._supported_extensions.copy()
```

**3. Register in DependencyContainer**:

```python
# src/dependencies.py
def get_parser_service(self) -> CompositeParserService:
    return CompositeParserService(
        parsers=[
            PDFParserService(),
            PlainTextParserService(),
            DOCXParserService(),  # <-- Add here
        ]
    )
```

**That's it!** No changes to use cases or controllers.

## 🔄 Complete Flow

```
1. User uploads PDF via API
   ↓
2. POST /api/v1/documents/upload
   ↓
3. Router validates file type
   ↓
4. CompositeParserService.parse()
   ↓
5. Routes to PDFParserService (based on .pdf extension)
   ↓
6. pymupdf4llm extracts structured text
   ↓
7. Returns markdown-formatted text
   ↓
8. Router calls SaveDocumentUseCase.execute()
   ↓
9. Existing flow: Chunk → Embed → Save
   ↓
10. Returns document_id
```

## 🎯 Benefits of This Architecture

### ✅ Separation of Concerns

- Parser logic isolated from business logic
- Use cases don't know about file formats
- Easy to swap parsing libraries

### ✅ Open/Closed Principle

- Open for extension (add new parsers)
- Closed for modification (existing code unchanged)

### ✅ Strategy Pattern

- Runtime selection of parser
- No if/else chains for file types

### ✅ Testability

- Mock parsers for testing
- Test each parser independently

## 🧪 Testing

### Unit Test (Mock Parser)

```python
def test_upload_document_with_parser():
    # Mock parser
    mock_parser = Mock(spec=DocumentParserService)
    mock_parser.parse.return_value = "Extracted text content"
    mock_parser.supports_file_type.return_value = True

    # Test endpoint
    response = upload_document_file(
        file=mock_file,
        name="Test",
        description="Test doc",
        use_case=mock_use_case,
        repository=mock_repository,
        parser=mock_parser
    )

    # Verify parser was called
    mock_parser.parse.assert_called_once()
```

### Integration Test (Real PDF)

```python
async def test_pdf_parser_real_file():
    parser = PDFParserService()

    with open("test.pdf", "rb") as f:
        content = f.read()

    text = await parser.parse(content, "test.pdf")

    assert len(text) > 0
    assert "expected content" in text.lower()
```

## 📊 Comparison: Before vs After

### ❌ Before (No File Support)

```python
# API only accepts JSON with text content
POST /documents
{
  "name": "My Document",
  "description": "...",
  "content": "User must manually copy/paste text here..."
}
```

**Problems**:

- ❌ Can't upload files
- ❌ User must manually extract text
- ❌ No support for PDFs, Word docs
- ❌ Not practical for real-world use

### ✅ After (File Upload Support)

```bash
# API accepts file uploads
curl -X POST "/documents/upload" \
  -F "file=@research_paper.pdf" \
  -F "name=Research Paper" \
  -F "description=AI paper"
```

**Benefits**:

- ✅ Direct file uploads
- ✅ Automatic text extraction
- ✅ Supports multiple file types
- ✅ Production-ready workflow

## 📚 Libraries Used

### pymupdf4llm

**Purpose**: LLM-optimized PDF text extraction  
**GitHub**: https://github.com/pymupdf/RAG  
**PyPI**: https://pypi.org/project/pymupdf4llm/

**Why this over alternatives?**

| Library         | Pros                                                             | Cons                                     |
| --------------- | ---------------------------------------------------------------- | ---------------------------------------- |
| **pymupdf4llm** | ✅ LLM-optimized<br>✅ Preserves structure<br>✅ Markdown output | - Newer library                          |
| PyPDF2          | ✅ Popular<br>✅ Stable                                          | ❌ Basic text dump<br>❌ Loses structure |
| pdfplumber      | ✅ Good for tables                                               | ❌ Complex API<br>❌ Not LLM-focused     |
| pypdf           | ✅ Maintained fork                                               | ❌ Still basic extraction                |

**For RAG pipelines, pymupdf4llm is the best choice.**

## 🚀 Future Enhancements

### Planned Features

1. **DOCX Support** (python-docx)
2. **HTML Support** (BeautifulSoup4)
3. **CSV/Excel Support** (pandas)
4. **Image OCR** (pytesseract + PIL)
5. **URL Scraping** (requests + BeautifulSoup4)

### Configuration

Add to `src/config.py`:

```python
@dataclass
class ParserConfig:
    """Parser configuration."""
    max_file_size: int = 10 * 1024 * 1024  # 10MB
    allowed_extensions: list[str] = field(default_factory=list)
    ocr_enabled: bool = False
```

## 💡 Key Takeaways

1. ✅ **Parsers are adapters** (implementation details)
2. ✅ **Use cases are unchanged** (business logic stays pure)
3. ✅ **Easy to extend** (add new file types without touching existing code)
4. ✅ **Strategy pattern** (CompositeParser routes to correct parser)
5. ✅ **pymupdf4llm** (best choice for RAG/LLM pipelines)
6. ✅ **Production-ready** (real file uploads, not just JSON)

This architecture makes the RAG pipeline **production-ready** for real-world document processing! 🎉
