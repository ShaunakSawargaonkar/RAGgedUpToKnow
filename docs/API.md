# API Reference

Base URL: `http://localhost:8000`

All endpoints except `/health` require authentication. See [AUTH.md](AUTH.md) for details.

---

## Health Check

### `GET /health`

No authentication required.

**Response `200`**
```json
{ "status": "healthy" }
```

---

## Upload Document

### `POST /documents/upload`

Upload a PDF file. The server will:
1. Validate it's a PDF under 50 MB
2. Extract text and split into chunks
3. Upload the raw PDF to Supabase Storage
4. Embed all chunks and store them in Pinecone
5. Save document metadata in PostgreSQL

**Request**
- Content-Type: `multipart/form-data`
- Body: `file` — the PDF file

**Example (cURL)**
```bash
curl -X POST http://localhost:8000/documents/upload \
  -H "Authorization: Bearer <token>" \
  -F "file=@my-textbook.pdf"
```

**Response `201`**
```json
{
  "id": "ad82f975-1f8b-45cb-a9d3-536d72fdb57e",
  "filename": "my-textbook.pdf",
  "chunk_count": 142,
  "created_at": "2026-03-24T10:30:00.000Z"
}
```

**Error Responses**

| Status | Condition |
|---|---|
| `401` | Missing or invalid auth token |
| `422` | Not a PDF, exceeds 50 MB, or contains no extractable text |

---

## List Documents

### `GET /documents/`

Returns all documents uploaded by the authenticated user, newest first.

**Example (cURL)**
```bash
curl http://localhost:8000/documents/ \
  -H "Authorization: Bearer <token>"
```

**Response `200`**
```json
[
  {
    "id": "ad82f975-1f8b-45cb-a9d3-536d72fdb57e",
    "filename": "my-textbook.pdf",
    "chunk_count": 142,
    "created_at": "2026-03-24T10:30:00.000Z"
  }
]
```

---

## Delete Documents

### `DELETE /documents/`

Delete a specific document or all documents for the current user. Removes from all stores (PostgreSQL, Supabase Storage, Pinecone).

**Query Parameters**
- `document_id` (string, optional) — UUID of a specific document to delete. Omit to delete all.

**Example: Delete One (cURL)**
```bash
curl -X DELETE "http://localhost:8000/documents/?document_id=ad82f975-1f8b-45cb-a9d3-536d72fdb57e" \
  -H "Authorization: Bearer <token>"
```

**Example: Delete All (cURL)**
```bash
curl -X DELETE http://localhost:8000/documents/ \
  -H "Authorization: Bearer <token>"
```

**Response `200`**
```json
{ "deleted": 1 }
```

**Error Responses**

| Status | Condition |
|---|---|
| `401` | Missing or invalid auth token |

---

## Query Document

### `POST /documents/{document_id}/query`

Ask a question about a specific document. The server will:
1. Verify the document exists and belongs to the user
2. Run the LangGraph RAG workflow (retrieve → generate)
3. Return the answer with source chunks

**Path Parameters**
- `document_id` (UUID) — the document to query

**Request Body**
```json
{
  "question": "What are the main themes discussed in chapter 3?"
}
```

**Example (cURL)**
```bash
curl -X POST http://localhost:8000/documents/ad82f975-1f8b-45cb-a9d3-536d72fdb57e/query \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"question": "What are the main themes discussed in chapter 3?"}'
```

**Response `200`**
```json
{
  "answer": "Chapter 3 focuses on three main themes: ...",
  "sources": [
    {
      "text": "The third chapter explores the relationship between...",
      "chunk_index": 42
    },
    {
      "text": "Furthermore, the author argues that...",
      "chunk_index": 45
    }
  ],
  "document_id": "ad82f975-1f8b-45cb-a9d3-536d72fdb57e"
}
```

**Error Responses**

| Status | Condition |
|---|---|
| `401` | Missing or invalid auth token |
| `404` | Document not found or doesn't belong to user |

---

## Response Models

### DocumentResponse

| Field | Type | Description |
|---|---|---|
| `id` | UUID | Document unique identifier |
| `filename` | string | Original PDF filename |
| `chunk_count` | int | Number of text chunks created |
| `created_at` | datetime | Upload timestamp (UTC) |

### QueryResponse

| Field | Type | Description |
|---|---|---|
| `answer` | string | LLM-generated answer grounded in the document |
| `sources` | SourceChunk[] | Retrieved chunks used to generate the answer |
| `document_id` | UUID | The document that was queried |

### SourceChunk

| Field | Type | Description |
|---|---|---|
| `text` | string | The text content of the chunk |
| `chunk_index` | int | Position of this chunk in the document |

---

## Interactive Docs

FastAPI auto-generates interactive API docs:

- **Swagger UI** — `http://localhost:8000/docs`
- **ReDoc** — `http://localhost:8000/redoc`
