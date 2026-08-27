from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.core.config import settings
from app.db.session import get_db
from app.models.document import Document
from app.schemas.rag import AskRequest, AskResponse, DocumentOut, SourceOut, UploadResult
from app.services.ai import ai_service
from app.services.ingestion import ingest_document
from app.services.retrieval import build_context, retrieve

router = APIRouter()


@router.post("/documents", response_model=UploadResult, status_code=status.HTTP_201_CREATED)
def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)) -> UploadResult:
    content = file.file.read(settings.max_upload_bytes + 1)
    if len(content) > settings.max_upload_bytes:
        raise HTTPException(status_code=413, detail="File is too large")
    try:
        document, chunk_count = ingest_document(db, file.filename or "document.txt", file.content_type or "", content)
    except ValueError as exc:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RuntimeError as exc:
        db.rollback()
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    return UploadResult(id=document.id, filename=document.filename, chunks=chunk_count)


@router.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return list(db.scalars(select(Document).order_by(Document.created_at.desc())).all())


@router.delete("/documents/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_document(document_id: int, db: Session = Depends(get_db)) -> None:
    document = db.get(Document, document_id)
    if not document:
        raise HTTPException(status_code=404, detail="Document not found")
    db.delete(document)
    db.commit()


@router.post("/ask", response_model=AskResponse)
def ask(payload: AskRequest, db: Session = Depends(get_db)) -> AskResponse:
    try:
        chunks = retrieve(db, payload.question, payload.top_k)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    if not chunks:
        return AskResponse(answer="The knowledge base is empty or no chunks were retrieved.", sources=[])

    context = build_context(chunks)
    try:
        answer = ai_service.answer(payload.question, context)
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    sources = [
        SourceOut(
            document_id=chunk.document_id,
            filename=chunk.filename,
            chunk_index=chunk.chunk_index,
            score=round(chunk.score, 4),
            preview=chunk.content[:240],
        )
        for chunk in chunks
    ]
    return AskResponse(answer=answer, sources=sources)
