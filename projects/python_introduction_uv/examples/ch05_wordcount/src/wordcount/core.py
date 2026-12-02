"""単語を数える処理をまとめたモジュールである。

画面表示（rich）から切り離しておくことで、pytest で簡単に検査できる。
"""

import re
from collections import Counter

# 英字・数字・アポストロフィの連続を 1 つの単語とみなす
WORD_PATTERN = re.compile(r"[A-Za-z0-9']+")


def count_words(text: str) -> Counter[str]:
    """文字列に含まれる単語を、大文字と小文字を区別せずに数える。

    >>> count_words("uv is fast. UV is simple.")["uv"]
    2
    """
    words = (word.lower() for word in WORD_PATTERN.findall(text))
    return Counter(words)


def top_words(counter: Counter[str], limit: int) -> list[tuple[str, int]]:
    """出現回数の多い順に、上位 limit 件の (単語, 回数) を返す。

    回数が同じ場合は単語のアルファベット順に並べる。
    """
    if limit < 1:
        raise ValueError("limit は 1 以上を指定する")
    ranked = sorted(counter.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:limit]
