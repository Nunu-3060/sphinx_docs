"""本文の項目から五十音順の索引ページ（appendix/kana_index.rst）を生成する。

各項目は次の形で書かれているものとする。

    .. yomi: よみがな

    .. _p-label:

    見出し
    ^^^^^^
"""

import os
import re
import unicodedata

ITEM_PATTERN = re.compile(
    r"^\.\. yomi: (?P<yomi>.+?)\s*\n\n\.\. _(?P<label>[a-z][\w-]*):\s*\n\n(?P<title>.+?)\s*\n\^+\s*$",
    re.MULTILINE,
)

TARGET_DIRS = ["region", "theme", "appendix"]

ROWS = [
    ("あ行", "あいうえお"),
    ("か行", "かきくけこ"),
    ("さ行", "さしすせそ"),
    ("た行", "たちつてと"),
    ("な行", "なにぬねの"),
    ("は行", "はひふへほ"),
    ("ま行", "まみむめも"),
    ("や行", "やゆよ"),
    ("ら行", "らりるれろ"),
    ("わ行", "わをん"),
]

SMALL_TO_LARGE = str.maketrans("ぁぃぅぇぉっゃゅょゎ", "あいうえおつやゆよわ")

HEADER = """.. このファイルは _scripts/make_index.py が自動生成する。直接編集しない。

.. _kana-index:

付録 E　索引
============

本書の第 1 部・第 2 部・付録で見出しとして取り上げた格言・ことわざを、読みの五十音順に並べた。

"""


def _base_kana(text: str) -> str:
    """濁点・半濁点・小書き文字を取り除いた比較用の文字列を返す。"""
    hira = "".join(chr(ord(c) - 0x60) if "ァ" <= c <= "ヶ" else c for c in text)
    decomposed = unicodedata.normalize("NFD", hira)
    stripped = "".join(c for c in decomposed if c not in "゙゚")
    return unicodedata.normalize("NFC", stripped).translate(SMALL_TO_LARGE)


def _row_of(yomi: str) -> str:
    head = _base_kana(yomi)[:1]
    for name, chars in ROWS:
        if head in chars:
            return name
    return "その他"


def collect(srcdir: str) -> list[tuple[str, str, str]]:
    """(読み, ラベル, 見出し) のリストを返す。"""
    items = []
    for sub in TARGET_DIRS:
        folder = os.path.join(srcdir, sub)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            if not name.endswith(".rst") or name == "kana_index.rst":
                continue
            with open(os.path.join(folder, name), encoding="utf-8") as f:
                text = f.read()
            for m in ITEM_PATTERN.finditer(text):
                items.append((m.group("yomi"), m.group("label"), m.group("title")))
    return items


def render(items: list[tuple[str, str, str]]) -> str:
    items = sorted(items, key=lambda t: (_base_kana(t[0]), t[0]))
    groups: dict[str, list[tuple[str, str, str]]] = {}
    for item in items:
        groups.setdefault(_row_of(item[0]), []).append(item)
    lines = [HEADER]
    for name, _ in ROWS + [("その他", "")]:
        if name not in groups:
            continue
        lines.append(name)
        lines.append("-" * (len(name) * 2))
        lines.append("")
        lines.append(".. rst-class:: kana-index")
        lines.append("")
        for _, label, _title in groups[name]:
            lines.append(f"* :ref:`{label}`")
        lines.append("")
    return "\n".join(lines)


def main(srcdir: str) -> None:
    content = render(collect(srcdir))
    path = os.path.join(srcdir, "appendix", "kana_index.rst")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            if f.read() == content:
                return
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


if __name__ == "__main__":
    main(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
