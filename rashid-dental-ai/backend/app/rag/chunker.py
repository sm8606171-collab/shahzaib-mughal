"""
Splits markdown documents into chunks based on headings (## / ###).
Each chunk keeps track of its source file and the heading it belongs to,
so the chatbot can display "source-aware" answers.
"""
import re
from dataclasses import dataclass

from app.rag.loader import MarkdownDoc

HEADING_RE = re.compile(r"^(#{1,3})\s+(.*)$", re.MULTILINE)


@dataclass
class Chunk:
    chunk_id: str
    file: str
    heading: str
    content: str


def chunk_markdown(docs: list[MarkdownDoc], max_chars: int = 1200) -> list[Chunk]:
    chunks: list[Chunk] = []

    for doc in docs:
        text = doc.text
        matches = list(HEADING_RE.finditer(text))

        if not matches:
            # No headings at all — treat whole file as one chunk.
            _append_chunk(chunks, doc.filename, doc.filename, text, max_chars)
            continue

        # Content before the first heading (rare, but handle gracefully).
        if matches[0].start() > 0:
            preamble = text[: matches[0].start()].strip()
            if preamble:
                _append_chunk(chunks, doc.filename, doc.filename, preamble, max_chars)

        for i, m in enumerate(matches):
            heading_text = m.group(2).strip()
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
            body = text[start:end].strip()
            if not body:
                continue
            _append_chunk(chunks, doc.filename, heading_text, body, max_chars)

    return chunks


def _append_chunk(chunks: list[Chunk], file: str, heading: str, content: str, max_chars: int):
    """Further splits overly long sections so no single chunk is too big for embedding/context."""
    content = content.strip()
    if len(content) <= max_chars:
        chunks.append(Chunk(chunk_id=f"{file}::{heading}::{len(chunks)}", file=file, heading=heading, content=content))
        return

    # Split long content into paragraph-based sub-chunks.
    paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
    buf = ""
    for p in paragraphs:
        if len(buf) + len(p) + 2 <= max_chars:
            buf = f"{buf}\n\n{p}".strip()
        else:
            if buf:
                chunks.append(Chunk(chunk_id=f"{file}::{heading}::{len(chunks)}", file=file, heading=heading, content=buf))
            buf = p
    if buf:
        chunks.append(Chunk(chunk_id=f"{file}::{heading}::{len(chunks)}", file=file, heading=heading, content=buf))
