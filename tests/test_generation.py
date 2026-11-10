from portfolio_rag.generation import SYSTEM, build_prompt

CHUNKS = [
    {"title": "Football", "heading_path": "Football > Sporting CP", "url": "/", "images": [], "text": "Football > Sporting CP\n\nI'm a fan."},
    {
        "title": "Saab thesis",
        "heading_path": "Saab thesis > Results",
        "url": "/?project=saab-thesis",
        "images": [{"src": "/x.webp", "alt": "a", "caption": ""}],
        "text": "Saab thesis > Results\n\nF1 0.91.",
    },
]


def test_context_is_numbered_in_retrieval_order():
    messages, _ = build_prompt("Which club?", CHUNKS)
    user = messages[1]["content"]
    assert messages[0] == {"role": "system", "content": SYSTEM}
    assert user.index("[1] Football > Sporting CP") < user.index("[2] Saab thesis > Results")
    assert user.endswith("<question>\nWhich club?\n</question>")
    assert user.index("</context>") < user.index("<question>")  # visitor input kept apart from trusted context


def test_sources_map_citation_numbers_to_url_heading_and_images():
    _, sources = build_prompt("q", CHUNKS)
    assert [s["n"] for s in sources] == [1, 2]
    assert sources[1]["url"] == "/?project=saab-thesis"
    assert sources[1]["heading_path"] == "Saab thesis > Results"
    assert sources[1]["images"][0]["src"] == "/x.webp"


def test_no_chunks_still_builds_a_valid_prompt():
    messages, sources = build_prompt("q", [])
    assert sources == []
    assert "<question>\nq\n</question>" in messages[1]["content"]


def test_empty_model_answer_falls_back_instead_of_an_empty_bubble(monkeypatch):
    from portfolio_rag import generation, llm

    def blocked(messages, model=None):
        raise llm.EmptyAnswer("content_filter")

    monkeypatch.setattr(llm, "chat", blocked)
    assert generation.reply([]) == (generation.FALLBACK, {})
