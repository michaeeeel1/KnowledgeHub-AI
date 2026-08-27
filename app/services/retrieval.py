from dataclasses import dataclass
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.services.ai import ai_service


@dataclass(slots=True)
class RetrievedChunk:
    document_id: int
    filename: str
    chunk_index: int
    content: str
    distance: float

    @property
    def score(self) -> float:
        # Cosine distance is commonly in [0, 2]. This is a display score, not a calibrated probability.
        return max(0.0, min(1.0, 1.0 - self.distance))


def retrieve(db: Session, question: str, top_k: int) -> list[RetrievedChunk]:
    # Lazy model import keeps pure helper tests independent of a running pgvector stack.
    from app.models.document import Chunk, Document

    query_vector = ai_service.embed([question])[0]
    distance_expr = Chunk.embedding.cosine_distance(query_vector).label("distance")
    stmt = (
        select(Chunk, Document.filename, distance_expr)
        .join(Document, Document.id == Chunk.document_id)
        .order_by(distance_expr)
        .limit(top_k)
    )
    rows = db.execute(stmt).all()
    return [
        RetrievedChunk(
            document_id=chunk.document_id,
            filename=filename,
            chunk_index=chunk.chunk_index,
            content=chunk.content,
            distance=float(distance),
        )
        for chunk, filename, distance in rows
    ]


def build_context(chunks: list[RetrievedChunk]) -> str:
    sections = []
    for idx, chunk in enumerate(chunks, start=1):
        sections.append(
            f"[Source {idx}] filename={chunk.filename}; chunk={chunk.chunk_index}\n{chunk.content}"
        )
    return "\n\n---\n\n".join(sections)
