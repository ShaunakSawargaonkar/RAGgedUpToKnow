"""Lazy-initialised, process-level cached clients shared across all services."""

from functools import lru_cache

from google import genai
from langchain_google_genai import ChatGoogleGenerativeAI
from pinecone import Pinecone
from supabase import Client, create_client

from app.core.config import settings


@lru_cache(maxsize=1)
def get_supabase() -> Client:
    return create_client(settings.supabase_url, settings.supabase_service_key)


@lru_cache(maxsize=1)
def get_pinecone_index():
    return Pinecone(api_key=settings.pinecone_api_key).Index(settings.pinecone_index_name)


@lru_cache(maxsize=1)
def get_google_client() -> genai.Client:
    return genai.Client(api_key=settings.google_api_key)


@lru_cache(maxsize=1)
def get_llm() -> ChatGoogleGenerativeAI:
    return ChatGoogleGenerativeAI(
        model=settings.llm_model,
        google_api_key=settings.google_api_key,
    )
