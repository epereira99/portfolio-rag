import pytest

from portfolio_rag.guards import MAX_CHARS, clean_question


def test_normal_question_is_unchanged_including_non_ascii():
    assert clean_question("What did you do in Jönköping?") == "What did you do in Jönköping?"


def test_control_and_zero_width_characters_are_removed():
    assert clean_question("What\x00 is​ BASEN?\x1b") == "What is BASEN?"


def test_whitespace_and_newlines_are_collapsed():
    assert clean_question("  Where\n\n are   you\tbased? ") == "Where are you based?"


def test_empty_or_invisible_only_input_is_rejected():
    for text in ["", "   ", "​​", "\x00\n"]:
        with pytest.raises(ValueError, match="empty"):
            clean_question(text)


def test_too_long_input_is_rejected_not_truncated():
    assert clean_question("a" * MAX_CHARS) == "a" * MAX_CHARS
    with pytest.raises(ValueError, match="too long"):
        clean_question("a" * (MAX_CHARS + 1))
