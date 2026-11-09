from pathlib import Path

import pytest

from portfolio_rag.chunking import MAX_WORDS, chunk_document, load_corpus

DOC = """---
type: personal
title: Football
url: /
date: 2026-11-09
---

# Football

## Sporting CP
I'm a huge Sporting fan.
<!-- TODO: secret note -->

## Playing for FC Tadim
Twelve years at FC Tadim.

### U19 title
We won.

![Me holding the trophy](/personal/trophy.webp "Champions")

## Empty section
<!-- only a comment -->
"""


def test_sections_get_heading_paths_and_metadata():
    chunks = chunk_document(DOC, "personal/football")
    assert [c.heading_path for c in chunks] == [
        "Football > Sporting CP",
        "Football > Playing for FC Tadim",
        "Football > Playing for FC Tadim > U19 title",
    ]
    c = chunks[0]
    assert (c.doc_id, c.type, c.title, c.url) == ("personal/football", "personal", "Football", "/")
    assert c.text.startswith("Football > Sporting CP\n\n")


def test_comments_and_empty_sections_are_dropped():
    chunks = chunk_document(DOC, "personal/football")
    assert all("secret" not in c.text for c in chunks)
    assert all("Empty section" not in c.heading_path for c in chunks)


def test_images_move_to_metadata_but_alt_text_stays_searchable():
    u19 = chunk_document(DOC, "personal/football")[2]
    assert u19.images == [{"alt": "Me holding the trophy", "src": "/personal/trophy.webp", "caption": "Champions"}]
    assert "Photo: Me holding the trophy" in u19.text
    assert "/personal/trophy.webp" not in u19.text


def test_ids_are_stable_and_unique():
    a = chunk_document(DOC, "personal/football")
    b = chunk_document(DOC, "personal/football")
    assert [c.id for c in a] == [c.id for c in b]
    assert len({c.id for c in a}) == len(a)


def test_long_sections_are_split_with_overlap():
    words = [f"w{i}" for i in range(MAX_WORDS + 100)]
    doc = "---\ntype: faq\ntitle: T\nurl: /\ndate: x\n---\n## Long\n" + " ".join(words)
    chunks = chunk_document(doc, "faq")
    assert len(chunks) == 2
    assert chunks[0].text.split()[-1] in chunks[1].text  # overlap
    assert words[-1] in chunks[-1].text  # nothing lost at the end


def test_missing_front_matter_fails_loudly():
    with pytest.raises(ValueError):
        chunk_document("## No front-matter\ntext", "x")


def test_real_corpus_loads_and_skips_templates():
    chunks = load_corpus(Path(__file__).parents[1] / "corpus")
    assert chunks
    assert not any(c.doc_id.split("/")[-1].startswith("_") for c in chunks)
    assert all(c.type in {"project", "experience", "education", "personal", "faq"} for c in chunks)
