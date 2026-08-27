from sqlalchemy.orm import Session
from app.core.config import settings
from app.models.document import Chunk, Document
from app.services.ai import ai_service
from app.services.chunking import chunk_text
from app.services.extraction import extract_text


def ingest_document(db: Session, filename: str, content_type: str, content: bytes) -> tuple[Document, int]:
    text = extract_text(filename, content)
    chunks = chunk_text(text, settings.chunk_size, settings.chunk_overlap)
    if not chunks:
        raise ValueError("No extractable text found in document")

    embeddings = ai_service.embed(chunks)
    if len(embeddings) != len(chunks):
        raise RuntimeError("Embedding provider returned unexpected number of vectors")

    document = Document(filename=filename, content_type=content_type or "application/octet-stream")
    db.add(document)
    db.flush()

    db.add_all(
        Chunk(document_id=document.id, chunk_index=index, content=chunk, embedding=embedding)
        for index, (chunk, embedding) in enumerate(zip(chunks, embeddings, strict=True))
    )
    db.commit()
    db.refresh(document)
    return document, len(chunks)
