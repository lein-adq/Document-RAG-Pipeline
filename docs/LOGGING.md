# Logging Configuration

## Overview

The RAG Document Pipeline now includes comprehensive structured logging across all layers of the architecture. This helps you track request flows, debug issues, and monitor application health in development and production.

## Architecture Integration

The logging system follows the clean architecture pattern:

```
infrastructure/logging.py    <- Core logging setup
    ↓
app.py                       <- Application lifecycle logging
    ↓
├── presentation/routers/    <- API endpoint logging
├── use_cases/              <- Business logic logging
└── adapters/repositories/   <- Data access logging
```

## Configuration

### Environment Variables

Configure logging through environment variables (see `env.example`):

```bash
# Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL=INFO

# Optional: Write logs to file
LOG_FILE=logs/app.log

# Enable debug mode for verbose logging
DEBUG=false
```

### Log Levels

- **DEBUG**: Detailed diagnostic information (method calls, parameters, data flow)
- **INFO**: General informational messages (successful operations, workflows)
- **WARNING**: Non-critical issues (validation failures, not found errors)
- **ERROR**: Error messages with stack traces (exceptions, failures)
- **CRITICAL**: Critical failures requiring immediate attention

## Log Format

Logs follow a consistent, parseable format:

```
2025-10-15 17:41:09 | INFO     | src.app | Starting RAG Document Pipeline application
2025-10-15 17:41:09 | INFO     | src.use_cases.save_document | Starting document save workflow: name='MyDoc', file_type='pdf'
2025-10-15 17:41:10 | ERROR    | src.presentation.api.v1.routers.documents | Error uploading document 'MyDoc': 'UUID' object has no attribute 'replace'
```

Format: `timestamp | level | module | message`

## What's Logged

### Application Layer (`app.py`)

- Application startup/shutdown
- Configuration settings
- Database connection lifecycle

### Presentation Layer (`routers/*.py`)

- HTTP requests with method and path
- Request parameters (document names, queries)
- Response summaries
- Validation errors
- Internal server errors with full stack traces

### Use Case Layer (`use_cases/*.py`)

- Workflow initiation and completion
- Key business logic steps
- Data validation failures
- Processing metrics (chunk counts, result counts)

### Adapter Layer (`adapters/repositories/*.py`)

- Database operations (save, find, search)
- Query execution details
- Database errors with stack traces

## Usage Examples

### Development Mode

For detailed debugging during development:

```bash
export DEBUG=true
# or
export LOG_LEVEL=DEBUG
```

This will show:

- Detailed method call traces
- Data transformations
- Database query details
- Embedding generation progress

### Production Mode

For production with essential information:

```bash
export LOG_LEVEL=INFO
export LOG_FILE=/var/log/rag-pipeline/app.log
```

This will show:

- Request/response summaries
- Successful operations
- Errors with stack traces
- Performance metrics

### Error Investigation

When investigating errors, look for:

1. **Entry Point**: Find the API endpoint log

   ```
   INFO | src.presentation.api.v1.routers.documents | POST /documents/upload - Uploading file: 'doc.pdf'
   ```

2. **Workflow Steps**: Follow the use case execution

   ```
   INFO | src.use_cases.save_document | Starting document save workflow: name='doc.pdf'
   INFO | src.use_cases.save_document | Document chunked into 5 chunks
   INFO | src.use_cases.save_document | Generating embeddings for 5 chunks
   ```

3. **Error Location**: Identify where it failed
   ```
   ERROR | src.adapters.repositories.postgres_document_repository | Failed to save document: ...
   ```

## Logging Best Practices

### When to Log

- **INFO**: Successful operations, workflow milestones
- **DEBUG**: Detailed step-by-step execution (disabled in production)
- **WARNING**: Recoverable issues, validation failures
- **ERROR**: Exceptions and failures requiring investigation

### What NOT to Log

- Sensitive data (API keys, passwords, personal information)
- Full document content (use length/summary instead)
- Binary data or very long strings

### Current Logging Coverage

✅ **Covered:**

- Document upload (both JSON and file)
- Document retrieval
- Semantic search
- Chunking operations
- Embedding generation
- Database operations

## Troubleshooting

### No Logs Appearing

1. Check logging is initialized (happens automatically on app startup)
2. Verify `LOG_LEVEL` environment variable
3. Ensure `DEBUG` is set correctly

### Too Verbose

```bash
export LOG_LEVEL=WARNING  # Only warnings and errors
```

### Missing Context

```bash
export DEBUG=true  # Enable debug mode for full details
```

### Log File Issues

Ensure the directory exists:

```bash
mkdir -p logs
export LOG_FILE=logs/app.log
```

## Integration with Monitoring Tools

The structured log format is compatible with:

- **ELK Stack**: Easy parsing with Logstash
- **CloudWatch**: Direct log ingestion
- **Datadog**: Structured log parsing
- **Splunk**: Pattern extraction

Example parsing pattern:

```
%{TIMESTAMP_ISO8601:timestamp} \| %{LOGLEVEL:level}\s+\| %{DATA:module} \| %{GREEDYDATA:message}
```

## Future Enhancements

Potential improvements:

- [ ] Correlation IDs for request tracing
- [ ] Performance metrics (execution time)
- [ ] Structured JSON logging for production
- [ ] Log rotation and retention policies
- [ ] Integration with APM tools (OpenTelemetry)
