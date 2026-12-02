"""文字列を URL に使いやすい「スラッグ」に変換する小さなライブラリである。

「12 章 パッケージのビルドと公開」のサンプルとして、uv init --lib で作成した。

>>> from slugkit import slugify
>>> slugify("Hello, uv World!")
'hello-uv-world'
"""

import re
import unicodedata

__all__ = ["slugify"]

_NON_WORD = re.compile(r"[^a-z0-9]+")


def slugify(text: str, separator: str = "-") -> str:
    """文字列を小文字の英数字と区切り文字だけからなるスラッグに変換する。

    アクセント付きの文字は基本の文字に置き換え（例：é → e）、変換できない文字は区切り文字として扱う。
    """
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return _NON_WORD.sub(separator, ascii_text).strip(separator)
