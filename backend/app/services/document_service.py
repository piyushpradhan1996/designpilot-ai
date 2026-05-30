from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.models import DocumentChunk, KnowledgeDocument
from app.schemas import DocumentCreate, DocumentOut
from app.services.chunking_service import chunk_text
from app.services.json_helpers import list_from_json, list_to_json


def create_document(db: Session, payload: DocumentCreate) -> DocumentOut:
    document = KnowledgeDocument(
        title=payload.title,
        source_type=payload.source_type,
        tags_json=list_to_json(payload.tags),
        content=payload.content,
    )
    db.add(document)
    db.flush()

    chunks = chunk_text(payload.content)
    for chunk in chunks:
        chunk_row = DocumentChunk(
            document_id=document.id,
            chunk_id=f"doc-{document.id}-chunk-{chunk.index}",
            document_title=document.title,
            source_type=document.source_type,
            tags_json=document.tags_json,
            text=chunk.text,
            character_start=chunk.character_start,
            character_end=chunk.character_end,
        )
        db.add(chunk_row)

    db.commit()
    db.refresh(document)
    return document_to_schema(db, document)


def list_documents(db: Session) -> list[DocumentOut]:
    documents = list(db.scalars(select(KnowledgeDocument).order_by(KnowledgeDocument.created_at.desc())).all())
    return [document_to_schema(db, document) for document in documents]


def clear_documents(db: Session) -> None:
    db.execute(delete(DocumentChunk))
    db.execute(delete(KnowledgeDocument))
    db.commit()


def document_to_schema(db: Session, document: KnowledgeDocument) -> DocumentOut:
    chunk_count = db.scalar(select(func.count(DocumentChunk.id)).where(DocumentChunk.document_id == document.id)) or 0
    return DocumentOut(
        id=document.id,
        title=document.title,
        source_type=document.source_type,
        tags=list_from_json(document.tags_json),
        chunk_count=chunk_count,
        created_at=document.created_at,
    )

