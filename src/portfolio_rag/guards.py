"""Input guard: runs before a visitor's question reaches retrieval or the LLM."""

import unicodedata

MAX_CHARS = 500  # real questions are short; long inputs are mostly injection attempts and cost tokens


def clean_question(text: str) -> str:
    """Return the question with invisible characters removed and whitespace collapsed.

    Raises ValueError for empty or over-long input: rejecting is safer than truncating, which can change meaning.
    """
    # Unicode category "C": control chars, plus format chars such as zero-width spaces, a known way to hide
    # injected instructions from a human reading the logs.
    text = "".join(" " if unicodedata.category(ch).startswith("C") else ch for ch in text)
    text = " ".join(text.split())
    if not text:
        raise ValueError("The question is empty.")
    if len(text) > MAX_CHARS:
        raise ValueError(f"The question is too long (max {MAX_CHARS} characters).")
    return text
