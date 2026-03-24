# Architecture

## Project Structure

```
RAGImpli/
├── app/
│   ├── main.py                        # FastAPI app, CORS, router registration
│   ├── core/
│   │   ├── config.py                  # Pydantic Settings — all env vars
│   │   ├── clients.py                 # Singleton clients (Supabase, Pinecone, Google, Gemini)
│   │   └── exceptions.py             # Custom HTTP exceptions
│   ├── models/
│   │   ├── document.py               # DocumentResponse schema
│   │   └── query.py                  # QueryRequest, QueryResponse, SourceChunk schemas
│   ├── services/
│   │   ├── protocols.py              # Abstract service interfaces (Protocol classes)
│   │   ├── pdf_service.py            # PDF parsing + text chunking
│   │   ├── vector_service.py         # Embedding + Pinecone upsert/search/delete
│   │   ├── storage_service.py        # Supabase Storage upload/delete
│   │   └── document_service.py       # PostgreSQL document CRUD + delete
│   ├── usecases/
│   │   └── document_usecase.py       # Business orchestration (upload, list, delete)
│   ├── graph/
│   │   ├── state.py                  # RAGState TypedDict
│   │   ├── nodes.py                  # LangGraph nodes (retrieve, generate)
│   │   └── rag_graph.py              # Compiled LangGraph instance
│   └── api/
│       ├── deps.py                   # Auth dependency + use-case assembly
│       └── routes/
│           ├── documents.py          # POST /upload, GET /, DELETE /
│           └── query.py              # POST /{id}/query
├── supabase/
│   └── schema.sql                    # Database schema + RLS policies
├── docs/                             # Documentation
├── requirements.txt
├── Dockerfile
├── .env.example
└── .gitignore
```

## Layered Architecture

```
┌─────────────────────────────────────────┐
│              API Layer                  │
│   routes/documents.py, routes/query.py  │
│   deps.py (auth + DI)                   │
├─────────────────────────────────────────┤
│            Use Case Layer               │
│   document_usecase.py                   │
│   (orchestrates services per operation) │
├─────────────────────────────────────────┤
│           Orchestration Layer           │
│   graph/rag_graph.py                    │
│   graph/nodes.py (retrieve, generate)   │
├─────────────────────────────────────────┤
│            Service Layer                │
│   protocols.py   → abstract interfaces  │
│   pdf_service    → PDF parsing          │
│   vector_service → embeddings + search  │
│   storage_service → file upload/delete  │
│   document_service → DB CRUD            │
├─────────────────────────────────────────┤
│              Core Layer                 │
│   config.py  → env vars                 │
│   clients.py → singleton connections    │
│   exceptions.py → error types           │
├─────────────────────────────────────────┤
│          External Services              │
│   Supabase (PG + Storage + Auth)        │
│   Pinecone (vectors)                    │
│   Google GenAI (embeddings + LLM)       │
└─────────────────────────────────────────┘
```

Each layer only depends on the layers below it. Routes call use cases, use cases call services, services call external clients.

---

## Design Decisions

### Singleton Clients (`@lru_cache`)

All external clients are initialised once via `@lru_cache(maxsize=1)` in `clients.py`:

```python
@lru_cache(maxsize=1)
def get_pinecone_index():
    return Pinecone(api_key=...).Index(...)
```

This avoids reconnecting on every request while keeping the code testable — you can mock `get_pinecone_index()` in tests.

### Module-Level Service Instances

Services like `pdf_service`, `vector_service`, `document_service` are instantiated once at module level:

```python
# bottom of pdf_service.py
pdf_service = PDFService()
```

This is intentional: services are stateless (no instance data that changes per-request), so a single instance is sufficient. It avoids a dependency injection framework while remaining testable.

### LangGraph Compilation

The RAG graph is compiled once at import time:

```python
# rag_graph.py
rag_graph = _build_graph()
```

`_build_graph()` defines the node graph and compiles it. The compiled graph is a callable that can be invoked per-request with different state. This avoids re-parsing the graph definition on each request.

### Shared Document ID

A single UUID is generated in the upload use case and used as:
1. The Pinecone namespace (per-document isolation)
2. The Pinecone vector ID prefix (`{document_id}_chunk_{i}`)
3. The Supabase `documents.id` primary key

This ensures the query endpoint uses the Supabase `id` to look up vectors in Pinecone, and they always match.

### Per-Document Pinecone Namespaces

Each document's vectors are stored in their own Pinecone namespace (`namespace=document_id`). This provides:
- **Fast queries** — search space is limited to one document's chunks
- **Easy deletion** — `delete(delete_all=True, namespace=doc_id)` wipes all vectors
- **Natural isolation** — no metadata filters needed

Ownership is verified at the PostgreSQL level before any Pinecone query runs.

### Service Protocols (Abstract Interfaces)

`services/protocols.py` defines `Protocol` classes (`PDFParser`, `FileStorage`, `VectorStore`, `DocumentRepository`) that specify what each service can do without dictating how. This enables:
- Swapping implementations (e.g., Pinecone → Qdrant) without changing business logic
- Easy mocking in tests

### Use Case Layer

`usecases/document_usecase.py` centralises multi-service orchestration:
- `upload()` — parse → store → embed → save metadata
- `list()` — fetch user's documents
- `delete_one()` / `delete_all()` — remove from all stores

Routes are kept thin — they handle HTTP concerns only and delegate to use cases.

---

## Data Flow

### Upload Flow

```
Client                    FastAPI                   Services                External
  │                         │                          │                      │
  │ POST /documents/upload  │                          │                      │
  │ (PDF file)              │                          │                      │
  │────────────────────────>│                          │                      │
  │                         │  extract_chunks(bytes)   │                      │
  │                         │─────────────────────────>│ PDFService           │
  │                         │  chunks[]                │                      │
  │                         │<─────────────────────────│                      │
  │                         │                          │                      │
  │                         │  upload(bytes, path)     │                      │
  │                         │─────────────────────────>│ StorageService       │
  │                         │                          │──────────────────────>│ Supabase Storage
  │                         │                          │                      │
  │                         │  upsert_chunks(chunks)   │                      │
  │                         │─────────────────────────>│ VectorService        │
  │                         │                          │──embed──────────────>│ Google GenAI
  │                         │                          │<─embeddings──────────│
  │                         │                          │──upsert─────────────>│ Pinecone
  │                         │                          │                      │
  │                         │  create(doc metadata)    │                      │
  │                         │─────────────────────────>│ DocumentService      │
  │                         │                          │──insert─────────────>│ Supabase PG
  │                         │                          │                      │
  │  { id, filename, ... }  │                          │                      │
  │<────────────────────────│                          │                      │
```

### Query Flow

```
Client                    FastAPI                   LangGraph              External
  │                         │                          │                      │
  │ POST /documents/{id}/   │                          │                      │
  │   query                 │                          │                      │
  │ { "question": "..." }   │                          │                      │
  │────────────────────────>│                          │                      │
  │                         │  verify doc ownership    │                      │
  │                         │─────────────────────────>│ DocumentService      │
  │                         │                          │──select─────────────>│ Supabase PG
  │                         │                          │                      │
  │                         │  rag_graph.ainvoke(state) │                      │
  │                         │─────────────────────────>│                      │
  │                         │                          │                      │
  │                         │         ┌────────────────┤ Node: retrieve       │
  │                         │         │ embed query    │──embed──────────────>│ Google GenAI
  │                         │         │ search vectors │──query──────────────>│ Pinecone
  │                         │         │ return chunks  │<─matches─────────────│
  │                         │         └───────────────>│                      │
  │                         │                          │                      │
  │                         │         ┌────────────────┤ Node: generate       │
  │                         │         │ build prompt   │                      │
  │                         │         │ call LLM       │──invoke─────────────>│ Gemini 2.0 Flash
  │                         │         │ return answer  │<─response────────────│
  │                         │         └───────────────>│                      │
  │                         │                          │                      │
  │  { answer, sources[] }  │                          │                      │
  │<────────────────────────│                          │                      │
```

---

## Multi-User Isolation

Data isolation is enforced at two levels:

1. **Pinecone metadata filter** — every vector is tagged with `user_id`. Queries always include `filter={"user_id": {"$eq": current_user_id}}`. One user cannot retrieve another user's vectors.

2. **Supabase RLS** — the `documents` table has Row Level Security enabled with a policy that restricts access to rows where `user_id` matches the authenticated user.

3. **JWT auth** — the `user_id` is extracted from the Supabase-issued JWT token (HS256 signed). It is never accepted from the request body.

---

## LangGraph RAG Workflow

```
┌─────────────┐     ┌─────────────┐     ┌─────┐
│  retrieve   │────>│  generate   │────>│ END │
└─────────────┘     └─────────────┘     └─────┘
```

The graph is intentionally simple (two nodes). LangGraph's value here is **extensibility** — you can insert additional nodes without restructuring the codebase:

- **Query rewriting** — rephrase the user's question for better retrieval
- **Re-ranking** — score and filter retrieved chunks before generation
- **Citation extraction** — parse the LLM output for specific source references
- **Conditional branching** — route to different answer strategies based on question type
