"""Split the markdown corpus into heading-aware chunks."""

import re
import uuid
from dataclasses import dataclass, field
from pathlib import Path

MAX_WORDS = 300  # ~400 tokens; no section is this long today, so splitting is a safety net
OVERLAP_WORDS = 50

COMMENT = re.compile(r"<!--.*?-->", re.S)
HEADING = re.compile(r"^(#{1,3}) (.+)$")
IMAGE = re.compile(r'!\[([^\]]*)\]\((\S+?)(?:\s+"([^"]*)")?\)')
# Fixed namespace so the same chunk always gets the same id, which makes ingestion idempotent.
ID_NAMESPACE = uuid.UUID("6f1c2d3e-8a4b-4c5d-9e6f-7a8b9c0d1e2f")


@dataclass
class Chunk:
    id: str
    doc_id: str
    type: str
    title: str
    url: str
    heading_path: str
    text: str  # what gets embedded and shown to the LLM: heading path + section body
    images: list[dict] = field(default_factory=list)


def parse_front_matter(raw: str) -> tuple[dict, str]:
    """Split '---\\nkey: value\\n---\\nbody' into (metadata, body)."""
    if not raw.startswith("---\n"):
        raise ValueError("file must start with front-matter")
    header, body = raw[4:].split("\n---\n", 1)
    meta = dict(line.split(":", 1) for line in header.splitlines() if ":" in line)
    return {k.strip(): v.strip() for k, v in meta.items()}, body


def split_words(text: str) -> list[str]:
    """Cut text into overlapping windows of at most MAX_WORDS words."""
    words = text.split()
    if len(words) <= MAX_WORDS:
        return [text]
    step = MAX_WORDS - OVERLAP_WORDS
    return [" ".join(words[i : i + MAX_WORDS]) for i in range(0, len(words) - OVERLAP_WORDS, step)]


def chunk_document(raw: str, doc_id: str) -> list[Chunk]:
    meta, body = parse_front_matter(raw)
    body = COMMENT.sub("", body)

    path: list[str] = []  # current heading path, e.g. ["Football", "Playing for FC Tadim", "U19 title"]
    sections: list[tuple[str, list[str]]] = []
    for line in body.splitlines():
        if m := HEADING.match(line):
            level = len(m.group(1))
            path = path[: level - 1] + [m.group(2).strip()]
            sections.append((" > ".join(path), []))
        elif sections:
            sections[-1][1].append(line)

    chunks = []
    for heading_path, lines in sections:
        section = "\n".join(lines).strip()
        if not section:
            continue  # e.g. an H1 directly followed by an H2
        images = [{"alt": a, "src": s, "caption": c or ""} for a, s, c in IMAGE.findall(section)]
        # Keep the alt text in the chunk: the image itself is never embedded, its description is.
        section = IMAGE.sub(lambda m: f"Photo: {m.group(1)}", section)
        for i, piece in enumerate(split_words(section)):
            chunks.append(
                Chunk(
                    id=str(uuid.uuid5(ID_NAMESPACE, f"{doc_id}|{heading_path}|{i}")),
                    doc_id=doc_id,
                    type=meta["type"],
                    title=meta["title"],
                    url=meta["url"],
                    heading_path=heading_path,
                    text=f"{heading_path}\n\n{piece}",
                    images=images if i == 0 else [],
                )
            )
    return chunks


def load_corpus(corpus_dir: Path) -> list[Chunk]:
    """Chunk every .md file, skipping templates (files starting with '_')."""
    chunks = []
    for path in sorted(corpus_dir.rglob("*.md")):
        if path.name.startswith("_"):
            continue
        doc_id = path.relative_to(corpus_dir).with_suffix("").as_posix()  # e.g. "projects/saab-thesis"
        chunks += chunk_document(path.read_text(encoding="utf-8"), doc_id)
    return chunks
