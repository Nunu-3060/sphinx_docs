"""wordcount.core の単体テストである。

実行方法::

    uv run pytest
"""

import pytest

from wordcount.core import count_words, top_words


def test_count_words_ignores_case() -> None:
    counter = count_words("uv is fast. UV is simple.")
    assert counter["uv"] == 2
    assert counter["is"] == 2
    assert counter["fast"] == 1


def test_count_words_empty_text() -> None:
    assert count_words("") == {}


def test_top_words_sorts_by_count_then_word() -> None:
    counter = count_words("b a b c a b")
    assert top_words(counter, 2) == [("b", 3), ("a", 2)]


def test_top_words_rejects_invalid_limit() -> None:
    with pytest.raises(ValueError):
        top_words(count_words("a"), 0)
