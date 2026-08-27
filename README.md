# KnowledgeHub AI

KnowledgeHub AI is a compact Retrieval-Augmented Generation (RAG) service. It ingests TXT, Markdown, and PDF documents, splits them into chunks, creates embeddings with the OpenAI API, stores vectors in PostgreSQL + pgvector, retrieves semantically relevant chunks, and asks an LLM to answer using only the retrieved context.

## Architecture

```text
Upload document
      |
      v
Text extraction -> Chunking -> OpenAI Embeddings -> PostgreSQL + pgvector
                                                     |
Question -> OpenAI Embedding -> cosine search -------+
      |
      v
Top-k chunks -> prompt with sources -> OpenAI Responses API -> answer + citations
```

## Features

- FastAPI REST API + Swagger docs
- TXT, Markdown and PDF ingestion
- deterministic overlapping chunker
- OpenAI embeddings
- PostgreSQL with the pgvector extension
- cosine-distance semantic retrieval with an HNSW vector index
- OpenAI Responses API for answer generation
- grounded prompt that tells the model not to invent missing facts
- source metadata returned with every answer
- document listing/deletion
- SQLAlchemy 2.x
- Docker Compose
- Pytest unit tests that do not require an API key
- optional mock AI mode for local architecture demos

## Quick start

1. Copy environment variables:

```bash
cp .env.example .env
```

2. Put your OpenAI API key into `.env`:

```text
OPENAI_API_KEY=...
```

3. Start:

```bash
docker compose up --build
```

4. Open:

```text
http://localhost:8001/docs
```

## API

### Upload a document

`POST /api/v1/documents`

Multipart field: `file`

Supported extensions: `.txt`, `.md`, `.pdf`

Example response:

```json
{
  "id": 1,
  "filename": "internship.md",
  "chunks": 8
}
```

### Ask a question

`POST /api/v1/ask`

```json
{
  "question": "What does the internship selection process include?",
  "top_k": 5
}
```

Example response:

```json
{
  "answer": "...",
  "sources": [
    {
      "document_id": 1,
      "filename": "internship.md",
      "chunk_index": 3,
      "score": 0.87,
      "preview": "..."
    }
  ]
}
```

### Other endpoints

- `GET /api/v1/documents`
- `DELETE /api/v1/documents/{id}`
- `GET /health`

## Mock mode

If you only want to run the architecture without spending API credits, set:

```text
MOCK_AI=true
```

Mock mode creates deterministic local vectors and a deterministic answer. It is for development/testing only; real RAG usage should use OpenAI embeddings and a real generation model.

## Tests

```bash
pytest -q
```

## Security / production notes

This is a portfolio project, not a hardened multi-tenant SaaS. A production version should add authentication, upload size limits at the proxy layer, malware scanning, tenant isolation, rate limiting, observability, and a proper asynchronous ingestion queue for large document sets.
