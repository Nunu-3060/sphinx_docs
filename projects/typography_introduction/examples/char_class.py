"""文字列の各文字を組版上の文字クラスに分類して表示する。

JLReq（日本語組版処理の要件）の文字クラスを簡略化したものと、
Unicode の East Asian Width（UAX #11）および一般カテゴリを並べて表示する。

使い方::

    python char_class.py "「組版」は、Typesetting のこと。"
"""

from __future__ import annotations

import sys
import unicodedata

# JLReq の文字クラスを簡略化したもの。キーはクラス名、値はそのクラスに属する文字。
OPENING_BRACKETS = "「『（［｛〔〈《【〘〖〝‘“(["
CLOSING_BRACKETS = "」』）］｝〕〉》】〙〗〟’”)]"
HYPHENS = "‐〜゠–"
DIVIDING_PUNCTUATION = "？！?!‼⁇⁈⁉"
MIDDLE_DOTS = "・：；:;"
FULL_STOPS = "。."
COMMAS = "、,"
INSEPARABLE = "—―…‥〳〴〵"
ITERATION_MARKS = "ヽヾゝゞ々〻"
PROLONGED_SOUND_MARK = "ー"
SMALL_KANA = "ぁぃぅぇぉっゃゅょゎゕゖァィゥェォッャュョヮヵヶㇰㇱㇲㇳㇴㇵㇶㇷㇸㇹㇺㇻㇼㇽㇾㇿ"

CHAR_CLASSES: list[tuple[str, str]] = [
    ("始め括弧類", OPENING_BRACKETS),
    ("終わり括弧類", CLOSING_BRACKETS),
    ("ハイフン類", HYPHENS),
    ("区切り約物", DIVIDING_PUNCTUATION),
    ("中点類", MIDDLE_DOTS),
    ("句点類", FULL_STOPS),
    ("読点類", COMMAS),
    ("分離禁止文字", INSEPARABLE),
    ("繰返し記号", ITERATION_MARKS),
    ("長音記号", PROLONGED_SOUND_MARK),
    ("小書きの仮名", SMALL_KANA),
]


def char_class(ch: str) -> str:
    """文字 ch の文字クラス名を返す。"""
    for name, members in CHAR_CLASSES:
        if ch in members:
            return name
    if ch == "　":
        return "和字間隔"
    if ch == " ":
        return "欧文間隔"
    if "ぁ" <= ch <= "ゟ":
        return "平仮名"
    if "゠" <= ch <= "ヿ":
        return "片仮名"
    if unicodedata.east_asian_width(ch) in ("W", "F"):
        return "漢字等"
    return "欧文用文字"


def describe(text: str) -> list[tuple[str, str, str, str, str]]:
    """各文字について (文字, 符号位置, 文字クラス, East Asian Width, 一般カテゴリ) を返す。"""
    rows: list[tuple[str, str, str, str, str]] = []
    for ch in text:
        rows.append(
            (
                ch,
                f"U+{ord(ch):04X}",
                char_class(ch),
                unicodedata.east_asian_width(ch),
                unicodedata.category(ch),
            )
        )
    return rows


def main(argv: list[str]) -> None:
    text = argv[1] if len(argv) > 1 else "「組版」は、Typesetting のこと。"
    print("文字  符号位置  文字クラス      EAW  カテゴリ")
    for ch, code, cls, eaw, cat in describe(text):
        # 全角文字は表示幅が 2 なので、桁をそろえるために空白の数を変える。
        shown = ch if ch.strip() else "SP"
        wide = unicodedata.east_asian_width(ch) in ("W", "F", "A") or shown == "SP"
        pad = " " if wide else "  "
        print(f"{shown}{pad}   {code:8s}  {cls}{'　' * (8 - len(cls))}{eaw:4s} {cat}")


if __name__ == "__main__":
    main(sys.argv)
