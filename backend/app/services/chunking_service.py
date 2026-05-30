from dataclasses import dataclass


@dataclass(frozen=True)
class Chunk:
    index: int
    text: str
    character_start: int
    character_end: int


def chunk_text(content: str, chunk_size: int = 650, chunk_overlap: int = 90) -> list[Chunk]:
    clean = " ".join(content.split())
    if not clean:
        return []

    chunks: list[Chunk] = []
    start = 0
    index = 1
    while start < len(clean):
        end = min(start + chunk_size, len(clean))
        if end < len(clean):
            sentence_break = clean.rfind(". ", start, end)
            if sentence_break > start + int(chunk_size * 0.55):
                end = sentence_break + 1
        chunks.append(Chunk(index=index, text=clean[start:end].strip(), character_start=start, character_end=end))
        if end >= len(clean):
            break
        start = max(end - chunk_overlap, 0)
        index += 1
    return chunks

