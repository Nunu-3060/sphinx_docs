"""禁則処理付きで日本語の文章を行分割する。

行長を全角 1 字分（1 em）を単位として指定し、文章を行に分ける。
禁則に違反する分割位置に当たった場合は、次のいずれかの方法で処理する。

* 追い込み（oikomi）: 約物の二分アキを詰めて、次の 1 字を前の行に入れる。
* 追い出し（oidashi）: 前の行の最後の字を次の行へ送り、残った行の字間を空ける。
* ぶら下げ（hanging）: 句点・読点に限り、行長の外にはみ出させる。

使い方::

    python kinsoku.py 12
"""

from __future__ import annotations

import sys
import unicodedata
from dataclasses import dataclass
from typing import Literal

from char_class import (
    CLOSING_BRACKETS,
    COMMAS,
    DIVIDING_PUNCTUATION,
    FULL_STOPS,
    HYPHENS,
    INSEPARABLE,
    ITERATION_MARKS,
    MIDDLE_DOTS,
    OPENING_BRACKETS,
    PROLONGED_SOUND_MARK,
    SMALL_KANA,
)

Mode = Literal["none", "oikomi", "oidashi"]

# 行頭に置いてはいけない文字（行頭禁則）。小書きの仮名と長音記号も含める（強い禁則）。
NOT_STARTING = (
    CLOSING_BRACKETS + HYPHENS + DIVIDING_PUNCTUATION + MIDDLE_DOTS + FULL_STOPS + COMMAS
    + ITERATION_MARKS + PROLONGED_SOUND_MARK + SMALL_KANA
)
# 行末に置いてはいけない文字（行末禁則）。
NOT_ENDING = OPENING_BRACKETS
# ぶら下げてよい文字。
HANGABLE = FULL_STOPS + COMMAS


def advance(ch: str) -> float:
    """文字 ch の字幅を em 単位で返す（全角は 1、半角は 0.5 とみなす）。"""
    return 1.0 if unicodedata.east_asian_width(ch) in ("W", "F", "A") else 0.5


def squeezable(ch: str) -> float:
    """文字 ch の字幅のうち、追い込みのときに詰めてよい量を em 単位で返す。

    全角の括弧類と句読点は字面が二分で、残りの二分がアキになっている。
    中点類は字面の前後に四分ずつのアキがある。
    """
    if advance(ch) < 1.0:
        return 0.0
    if ch in OPENING_BRACKETS + CLOSING_BRACKETS + FULL_STOPS + COMMAS + MIDDLE_DOTS:
        return 0.5
    return 0.0


def is_word_char(ch: str) -> bool:
    """欧文の単語や連数字を構成する文字なら True を返す。"""
    return ch.isascii() and (ch.isalnum() or ch in ".,%-")


def can_break(before: str, after: str) -> bool:
    """文字 before と after の間で改行してよいなら True を返す。"""
    if after in NOT_STARTING or before in NOT_ENDING:
        return False
    if before == after and before in INSEPARABLE:
        return False  # 「……」「――」は分割しない
    if is_word_char(before) and is_word_char(after):
        return False  # 欧文の単語と連数字は分割しない
    return True


@dataclass
class Line:
    """分割した 1 行を表す。

    Attributes:
        text: 行の文字列（ぶら下げた文字を含む）。
        method: この行に適用した処理（"normal"、"oikomi"、"oidashi"、"hanging"、"last"）。
        hanging: 行長の外にぶら下げた文字数。
    """

    text: str
    method: str
    hanging: int = 0

    @property
    def natural_width(self) -> float:
        """ぶら下げた文字を除いた、詰めも空けもしないときの行の長さ（em）。"""
        body = self.text[: len(self.text) - self.hanging]
        return sum(advance(ch) for ch in body)


def fit(text: str, start: int, line_length: float) -> int:
    """text[start:] のうち、行長 line_length に収まる最後の位置（終端の添字）を返す。"""
    width = 0.0
    end = start
    while end < len(text) and width + advance(text[end]) <= line_length + 1e-9:
        width += advance(text[end])
        end += 1
    return max(end, start + 1)


def break_lines(text: str, line_length: float, mode: Mode = "oikomi", hanging: bool = False) -> list[Line]:
    """text を行長 line_length（em）で行に分割する。

    Args:
        text: 分割する文章。
        line_length: 行長（em）。
        mode: 禁則に当たったときの処理。"none" なら禁則処理をしない。
        hanging: True なら句読点のぶら下げを優先して使う。
    """
    lines: list[Line] = []
    start = 0
    while start < len(text):
        end = fit(text, start, line_length)
        if end >= len(text):
            lines.append(Line(text[start:], "last"))
            break
        if mode == "none" or can_break(text[end - 1], text[end]):
            lines.append(Line(text[start:end], "normal"))
            start = end
            continue

        # ぶら下げ: 行頭に来る句読点を 1 字だけ行末の外に出す。
        if hanging and text[end] in HANGABLE and (end + 1 >= len(text) or can_break(text[end], text[end + 1])):
            lines.append(Line(text[start:end + 1], "hanging", hanging=1))
            start = end + 1
            continue

        # 追い込み: 改行できる位置まで後ろの文字を取り込み、約物のアキで吸収できるか調べる。
        if mode == "oikomi":
            new_end = end
            while new_end < len(text) and not can_break(text[new_end - 1], text[new_end]):
                new_end += 1
            segment = text[start:new_end]
            overflow = sum(advance(ch) for ch in segment) - line_length
            if overflow <= sum(squeezable(ch) for ch in segment) + 1e-9:
                method = "last" if new_end >= len(text) else "oikomi"
                lines.append(Line(segment, method))
                start = new_end
                continue

        # 追い出し: 改行できる位置まで前に戻り、その後ろを次の行へ送る。
        new_end = end
        while new_end > start + 1 and not can_break(text[new_end - 1], text[new_end]):
            new_end -= 1
        lines.append(Line(text[start:new_end], "oidashi"))
        start = new_end
    return lines


def place(line: Line, line_length: float) -> list[tuple[str, float]]:
    """行の各文字の仮想ボディの左端の位置（em）を求める。

    追い込みの行では約物のアキを均等な割合で詰め、追い出しの行では字間を均等に空けて、
    行の長さを line_length にそろえる。最終行は詰めも空けもしない。
    """
    chars = list(line.text)
    body = chars[: len(chars) - line.hanging]
    excess = line_length - line.natural_width
    positions: list[tuple[str, float]] = []
    x = 0.0
    if line.method == "last" or abs(excess) < 1e-9:
        for ch in chars:
            positions.append((ch, x))
            x += advance(ch)
        return positions
    if excess < 0:
        total = sum(squeezable(ch) for ch in body)
        ratio = -excess / total if total > 0 else 0.0
        for ch in chars:
            cut = squeezable(ch) * ratio
            # 始め括弧類はアキが字面の前（左）、中点類は前後、その他は後ろにある。
            if ch in OPENING_BRACKETS:
                offset = cut
            elif ch in MIDDLE_DOTS:
                offset = cut / 2
            else:
                offset = 0.0
            positions.append((ch, x - offset))
            x += advance(ch) - cut
        return positions
    gap = excess / (len(body) - 1) if len(body) > 1 else 0.0
    for ch in chars:
        positions.append((ch, x))
        x += advance(ch) + gap
    return positions


SAMPLE = "組版とは、文字や図版を紙面や画面に配置する作業である。日本語の組版では「行頭禁則」や「行末禁則」といった規則にしたがって行を分割する。"


def main(argv: list[str]) -> None:
    length = float(argv[1]) if len(argv) > 1 else 12.0
    modes: tuple[Mode, ...] = ("none", "oikomi", "oidashi")
    for mode in modes:
        print(f"--- mode = {mode} ---")
        for line in break_lines(SAMPLE, length, mode):
            print(f"{line.text}{'　' * max(0, int(length - line.natural_width))}|{line.method}")
    print("--- hanging ---")
    for line in break_lines(SAMPLE, length, "oikomi", hanging=True):
        print(f"{line.text}|{line.method}")


if __name__ == "__main__":
    main(sys.argv)
