import fitz  # PyMuPDF
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.core.config import settings


class PDFService:
    def __init__(self) -> None:
        self._splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap,
        )

    def extract_chunks(self, pdf_bytes: bytes) -> list[str]:
        """Parse PDF bytes and return text chunks ready for embedding."""
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        full_text = " ".join(page.get_text() for page in doc)
        doc.close()

        if not full_text.strip():
            raise ValueError("PDF contains no extractable text.")

        return self._splitter.split_text(full_text)


pdf_service = PDFService()
