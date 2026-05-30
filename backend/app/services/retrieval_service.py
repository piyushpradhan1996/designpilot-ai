import re
from collections import Counter

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import DocumentChunk
from app.schemas import RetrievedContext


STOPWORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "be",
    "for",
    "from",
    "in",
    "is",
    "it",
    "of",
    "on",
    "or",
    "that",
    "the",
    "to",
    "with",
}


def retrieve_context(db: Session, query: str, top_k: int = 5) -> list[RetrievedContext]:
    query_tokens = _tokens(query)
    results: list[RetrievedContext] = []

    for chunk in db.scalars(select(DocumentChunk)).all():
        score = _score(query_tokens, chunk.text + " " + chunk.document_title + " " + chunk.source_type)
        if score <= 0:
            continue
        results.append(
            RetrievedContext(
                chunk_id=chunk.chunk_id,
                document_id=chunk.document_id,
                document_title=chunk.document_title,
                source_type=chunk.source_type,
                score=score,
                text=chunk.text,
                citation=f"[{chunk.document_title}, {chunk.chunk_id}]",
            )
        )

    return sorted(results, key=lambda item: item.score, reverse=True)[:top_k]


def _tokens(value: str) -> list[str]:
    return [token for token in re.findall(r"[a-zA-Z0-9]+", value.lower()) if token not in STOPWORDS and len(token) > 1]


def _score(query_tokens: list[str], text: str) -> float:
    if not query_tokens:
        return 0.0
    counts = Counter(_tokens(text))
    overlap = sum(counts[token] for token in query_tokens)
    title_bonus = 1 if any(token in text.lower() for token in query_tokens) else 0
    return round((overlap + title_bonus) / max(len(set(query_tokens)), 1), 3)

