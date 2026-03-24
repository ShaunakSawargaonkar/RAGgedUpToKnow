"""
This file sets up the main FastAPI application for the RAG Study Assistant.

It configures CORS middleware, includes routers for document and query endpoints, and provides a health check.

Methods:

- health(): Returns a health status dictionary.

Use: Entry point for the web API, handling requests for document uploads and queries.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import documents, query

app = FastAPI(
    title="RAG Study Assistant",
    description="Upload books as PDFs and ask questions powered by Gemini + Pinecone.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to your frontend origin in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(documents.router)
app.include_router(query.router)


@app.get("/health", tags=["health"])
def health() -> dict:
    return {"status": "healthy"}
