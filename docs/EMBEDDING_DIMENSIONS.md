# Embedding Dimensions Best Practices

## 🎯 Why Dimensions Must Match

**The Golden Rule**: Your database vector dimension **must exactly match** your embedding model's output dimension.

### ❌ What Happens If They Don't Match

```
Database expects:  VECTOR(1536)
Model produces:    384-dimensional vector
Result:           ❌ PostgreSQL ERROR - dimension mismatch
```

pgvector **requires** exact dimension matching. There's no automatic padding or truncation.

## 📊 Common Embedding Dimensions

| Model                      | Provider              | Dimensions | Speed       | Quality     |
| -------------------------- | --------------------- | ---------- | ----------- | ----------- |
| **all-MiniLM-L6-v2**       | Sentence Transformers | 384        | ⚡⚡⚡ Fast | ✅ Good     |
| **all-mpnet-base-v2**      | Sentence Transformers | 768        | ⚡⚡ Medium | ✅✅ Better |
| **text-embedding-3-small** | OpenAI                | 1536       | ⚡⚡ API    | ✅✅ Better |
| **text-embedding-3-large** | OpenAI                | 3072       | ⚡ API      | ✅✅✅ Best |
| **text-embedding-ada-002** | OpenAI                | 1536       | ⚡⚡ API    | ✅✅ Better |

## 🏗️ Current Setup

**Default Configuration**:

- Provider: **Sentence Transformers** (local, free)
- Model: **all-MiniLM-L6-v2**
- Dimensions: **384**
- Database: `VECTOR(384)`

**Why this choice?**

- ✅ **Free** - No API costs
- ✅ **Fast** - Local inference
- ✅ **Privacy** - Data never leaves your server
- ✅ **Good quality** - Sufficient for most RAG applications
- ✅ **Small storage** - 384 floats vs 1536

## 🔄 Migration Guide

### If You Haven't Created the Database Yet

Just run the migration:

```bash
psql -U postgres -d rag_pipeline -f database/migrations/001_init_schema.sql
```

This creates tables with `VECTOR(384)` - ready for Sentence Transformers!

### If You Already Created the Database (1536 dimensions)

**Option 1: Drop and recreate (EASIEST)**

```bash
# Drop existing database
psql -U postgres -c "DROP DATABASE IF EXISTS rag_pipeline;"
psql -U postgres -c "CREATE DATABASE rag_pipeline;"
psql -U postgres -d rag_pipeline -c "CREATE EXTENSION vector;"

# Run migration with correct dimensions
psql -U postgres -d rag_pipeline -f database/migrations/001_init_schema.sql
```

**Option 2: Alter existing database**

```bash
# Run the dimension update migration
psql -U postgres -d rag_pipeline -f database/migrations/002_update_vector_dimension.sql
```

**⚠️ WARNING**: This drops the `document_embeddings` table (deletes all embeddings)!

## 🔧 Switching Embedding Models

### Switching to OpenAI (1536 dimensions)

**1. Update environment:**

```env
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
OPENAI_API_KEY=sk-your-api-key-here
```

**2. Update database schema:**

```sql
-- In database/migrations/001_init_schema.sql
embedding VECTOR(1536) NOT NULL,  -- OpenAI dimension
```

**3. Drop and recreate database** (or run migration to alter)

**4. Restart application** - it will now use OpenAI

### Switching to Different Sentence Transformer Model

**Example: all-mpnet-base-v2 (768 dimensions)**

**1. Update environment:**

```env
EMBEDDING_PROVIDER=sentence_transformer
EMBEDDING_MODEL=all-mpnet-base-v2
```

**2. Update database schema:**

```sql
embedding VECTOR(768) NOT NULL,  -- mpnet dimension
```

**3. Drop and recreate database**

## 📝 Best Practices (from Web Research)

### ✅ DO:

1. **Fix dimensions to match your model**
   - Don't use dynamic dimensions
   - Exact match required by pgvector
2. **Choose dimension based on your needs**
   - Smaller (384): Faster, less storage, good quality
   - Larger (1536+): Better quality, more storage
3. **Consider storage implications**

   ```
   1 million chunks × 384 dimensions × 4 bytes = ~1.5 GB
   1 million chunks × 1536 dimensions × 4 bytes = ~6 GB
   ```

4. **Use dimensionality reduction if needed**

   - PCA, autoencoders for very high dimensions
   - But usually not necessary for RAG

5. **Document your choice**
   - Make it clear in schema comments
   - Update README with dimension info

### ❌ DON'T:

1. **Don't change dimensions without migrating**
   - Database and model must stay in sync
2. **Don't mix dimensions in one table**
   - One model = one dimension per table
3. **Don't forget to update indexes**
   - HNSW/IVFFlat indexes are dimension-specific

## 🧪 Testing Different Models

Create a test script to compare:

```python
# test_embedding_dimensions.py
from src.adapters.services.sentence_transformer_service import SentenceTransformerService
from src.adapters.services.openai_embedding_service import OpenAIEmbeddingService

async def test_dimensions():
    # Test SentenceTransformer
    st_service = SentenceTransformerService("all-MiniLM-L6-v2")
    st_embedding = await st_service.generate_embedding("test text")
    print(f"SentenceTransformer: {len(st_embedding)} dimensions")

    # Test OpenAI (if you have API key)
    # openai_service = OpenAIEmbeddingService("text-embedding-3-small")
    # openai_embedding = await openai_service.generate_embedding("test text")
    # print(f"OpenAI: {len(openai_embedding)} dimensions")
```

## 🚀 Production Checklist

Before deploying:

- [ ] **Verify model dimension** matches database schema
- [ ] **Test embedding generation** end-to-end
- [ ] **Check storage requirements** (dimensions × expected chunks)
- [ ] **Benchmark search performance** with your dimension size
- [ ] **Document the configuration** in README
- [ ] **Set up monitoring** for embedding generation failures

## 💡 Recommendation for This Project

**Stick with the current setup (384 dimensions)**:

✅ **Pros**:

- Free (no API costs)
- Fast (local inference)
- Privacy-preserving
- Good quality for RAG
- Lower storage costs

**Only switch to OpenAI if**:

- You need the absolute best quality
- Budget allows API costs
- You're okay with external API calls

## 🔍 Troubleshooting

### Error: "expected 1536 dimensions, not 384"

**Cause**: Database schema (1536) doesn't match model output (384)

**Solution**: Run migration to update dimension:

```bash
psql -U postgres -d rag_pipeline -f database/migrations/002_update_vector_dimension.sql
```

### Error: "vector length mismatch"

**Cause**: Trying to insert wrong dimension vector

**Solution**:

1. Check `EMBEDDING_PROVIDER` in your `.env`
2. Verify it matches your database schema
3. Restart the application

## 📚 References

- [pgvector documentation](https://github.com/pgvector/pgvector)
- [Sentence Transformers models](https://www.sbert.net/docs/pretrained_models.html)
- [OpenAI embedding models](https://platform.openai.com/docs/guides/embeddings)
- [JFrog: Utilizing LLMs with Embedding Stores](https://jfrog.com/blog/utilizing-llms-with-embedding-stores/)

---

**Bottom Line**: **Yes, fix your dimensions!** It's not just good practice—it's **required** for pgvector to work.
