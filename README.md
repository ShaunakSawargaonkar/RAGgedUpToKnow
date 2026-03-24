# RAG Study Assistant

A Retrieval-Augmented Generation (RAG) API that lets users upload PDF books and ask questions about them. Built for exam preparation — answers are grounded in the uploaded content using Gemini as the LLM.

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| **API Framework** | FastAPI | Async REST API with auto-generated docs |
| **LLM** | Google Gemini 2.0 Flash | Answer generation |
| **Embeddings** | Google `gemini-embedding-001` | Text → 3072-dim vectors |
| **Vector DB** | Pinecone (Serverless) | Similarity search over document chunks |
| **Database** | Supabase PostgreSQL | User–document metadata, auth users |
| **File Storage** | Supabase Storage | Raw PDF file storage |
| **Auth** | Supabase Auth (JWT) | User authentication & isolation |
| **Orchestration** | LangGraph | RAG workflow (retrieve → generate) |
| **PDF Parsing** | PyMuPDF (`fitz`) | Extract text from PDFs |
| **Chunking** | LangChain Text Splitters | Split text into embeddable chunks |

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/documents/upload` | Upload a PDF and index it |
| `GET` | `/documents/` | List user's uploaded documents |
| `DELETE` | `/documents/` | Delete one or all user documents |
| `POST` | `/documents/{id}/query` | Ask a question about a document |

## Quick Start

```bash
# 1. Clone and enter project
cd RAGImpli

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Fill in your keys (see docs/SETUP.md)

# 5. Run database migrations (see docs/SETUP.md)

# 6. Start server
uvicorn app.main:app --reload
```

API docs at `http://localhost:8000/docs`

## Documentation

- [**docs/SETUP.md**](docs/SETUP.md) — External service setup (Supabase, Pinecone, Google)
- [**docs/ARCHITECTURE.md**](docs/ARCHITECTURE.md) — System design, project structure, data flow
- [**docs/API.md**](docs/API.md) — API endpoint reference with request/response examples
- [**docs/AUTH.md**](docs/AUTH.md) — Authentication, user isolation, dev mode
- [**docs/DEPLOYMENT.md**](docs/DEPLOYMENT.md) — Docker and cloud deployment guide

## License

MIT
