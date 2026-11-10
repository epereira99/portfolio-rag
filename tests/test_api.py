import json

import pytest
from fastapi.testclient import TestClient

from portfolio_rag import api

ORIGIN = "https://eduardo-pereira-dev.vercel.app"
SOURCES = [
    {"n": 1, "title": "Saab thesis", "heading_path": "Saab > Results", "url": "/?project=saab-thesis",
     "images": [{"src": "/poster.webp", "alt": "poster", "caption": ""}]},
    {"n": 2, "title": "Football", "heading_path": "Football > Sporting CP", "url": "/", "images": []},
    {"n": 3, "title": "FAQ", "heading_path": "FAQ > Location", "url": "/", "images": []},
]


def events(response) -> list[tuple[str, object]]:
    out = []
    for block in response.text.strip().split("\n\n"):
        name, data = block.split("\n")
        out.append((name.removeprefix("event: "), json.loads(data.removeprefix("data: "))))
    return out


@pytest.fixture
def client(monkeypatch):
    api._asked.clear()
    monkeypatch.setattr(api, "answer", lambda q, **kw: {"text": "I did a thesis with Saab [1]. I love Sporting! [2]", "sources": SOURCES})
    return TestClient(api.app)


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_chat_streams_one_bubble_per_sentence_then_cited_links_and_images(client):
    r = client.post("/chat", json={"question": "Tell me about you"})
    assert r.headers["content-type"].startswith("text/event-stream")
    assert events(r) == [
        ("bubble", {"text": "I did a thesis with Saab."}),
        ("bubble", {"text": "I love Sporting!"}),
        ("links", [{"title": "Saab thesis", "url": "/?project=saab-thesis"}]),  # "/" sources get no link; [3] not cited
        ("images", [{"src": "/poster.webp", "alt": "poster", "caption": ""}]),
        ("done", {}),
    ]


def test_sixth_question_gets_the_fixed_contact_reply_without_calling_the_llm(client, monkeypatch):
    for _ in range(api.settings.questions_per_day):
        client.post("/chat", json={"question": "q"})
    monkeypatch.setattr(api, "answer", lambda q, **kw: pytest.fail("LLM must not be called over the limit"))
    bubbles = [d["text"] for e, d in events(client.post("/chat", json={"question": "q"})) if e == "bubble"]
    assert "Five questions in" in bubbles[0]
    assert any("eduardoluisvp99@gmail.com" in b for b in bubbles)


def test_limit_is_per_ip(client):
    for _ in range(api.settings.questions_per_day):
        client.post("/chat", json={"question": "q"}, headers={"Fly-Client-IP": "1.1.1.1"})
    r = client.post("/chat", json={"question": "q"}, headers={"Fly-Client-IP": "2.2.2.2"})
    assert "Five questions in" not in r.text


def test_invalid_input_is_rejected_and_does_not_use_a_question(client):
    assert client.post("/chat", json={"question": "   "}).status_code == 400
    assert client.post("/chat", json={"question": "a" * 501}).status_code == 422
    assert not api._asked  # nothing counted


def test_llm_failure_gives_a_friendly_reply_and_refunds_the_question(client, monkeypatch):
    def boom(q, **kw):
        raise RuntimeError("provider down")

    monkeypatch.setattr(api, "answer", boom)
    r = client.post("/chat", json={"question": "q"})
    assert "my brain just lagged" in r.text
    assert all(len(v) == 0 for v in api._asked.values())


def test_body_size_limit(client):
    r = client.post("/chat", content=b'{"question": "' + b"a" * 5000 + b'"}', headers={"Content-Type": "application/json"})
    assert r.status_code == 413


def test_cors_allows_only_the_portfolio_domain(client):
    ok = client.options("/chat", headers={"Origin": ORIGIN, "Access-Control-Request-Method": "POST"})
    assert ok.headers.get("access-control-allow-origin") == ORIGIN
    bad = client.options("/chat", headers={"Origin": "https://evil.example", "Access-Control-Request-Method": "POST"})
    assert "access-control-allow-origin" not in bad.headers


def test_emoji_after_a_sentence_stays_in_the_same_bubble():
    events = api.to_events("I only chat in English, so ask me again in English! 😊", [])
    assert [d["text"] for e, d in events if e == "bubble"] == ["I only chat in English, so ask me again in English! 😊"]
