"""日本語の文章の表記を機械的に検査する。

次の項目を検出して、行番号と桁位置とともに表示する。

* 全角英数字（「Ａ」「１」など）
* 半角カタカナ（「ｶ」など）
* 和文と英数字の間の半角空白の有無（本書の表記ルールに基づく）
* 波ダッシュ（〜 U+301C）と全角チルダ（～ U+FF5E）の混在
* 句読点の種類の混在（「、。」と「，．」）
* 表記ゆれ（「サーバー」と「サーバ」のように、同じ語の異なる表記が混在している）

使い方::

    python check_notation.py document.txt
    python check_notation.py < document.txt
"""

from __future__ import annotations

import re
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Finding:
    """検出結果を表す。"""

    line: int
    column: int
    message: str

    def __str__(self) -> str:
        return f"{self.line}:{self.column}: {self.message}"


# 表記ゆれの候補。各組の中の複数の表記が同じ文章に現れたら報告する。
# 正規表現の否定先読みで、「サーバ」が「サーバー」の一部として数えられないようにしている。
VARIANT_GROUPS: list[dict[str, str]] = [
    {"サーバー": "サーバー", "サーバ": "サーバ(?!ー)"},
    {"ユーザー": "ユーザー", "ユーザ": "ユーザ(?!ー)"},
    {"コンピューター": "コンピューター", "コンピュータ": "コンピュータ(?!ー)"},
    {"すべて": "すべて", "全て": "全て"},
    {"できる": "できる", "出来る": "出来る"},
    {"とき": "とき", "時": "(?<![0-9０-９同])時(?![間代刻点期])"},
]

JAPANESE = r"[ぁ-ヿ㐀-鿿々〆]"
ALNUM = r"[A-Za-z0-9]"


def is_japanese(ch: str) -> bool:
    """ひらがな・カタカナ・漢字なら True を返す。"""
    return re.fullmatch(JAPANESE, ch) is not None


def check_line(number: int, text: str) -> list[Finding]:
    """1 行分の文字列を検査する。"""
    findings: list[Finding] = []
    for match in re.finditer("[Ａ-Ｚａ-ｚ０-９]+", text):
        findings.append(Finding(number, match.start() + 1, f"全角英数字「{match.group()}」は半角にする"))
    for match in re.finditer("[｡-ﾟ]+", text):
        findings.append(Finding(number, match.start() + 1, f"半角カタカナ「{match.group()}」は全角にする"))
    for match in re.finditer(f"(?:{JAPANESE}{ALNUM}|{ALNUM}{JAPANESE})", text):
        findings.append(Finding(number, match.start() + 1, f"和文と英数字の間に半角空白が無い「{match.group()}」"))
    return findings


def check_mixture(lines: list[str]) -> list[Finding]:
    """文章全体で、同じ役割の異なる表記が混在していないか検査する。"""
    findings: list[Finding] = []
    pairs: list[tuple[str, dict[str, str]]] = [
        ("波ダッシュと全角チルダ", {"〜": "〜", "～": "～"}),
        ("句読点", {"、。": "[、。]", "，．": "[，．]"}),
    ]
    pairs += [("表記ゆれ", group) for group in VARIANT_GROUPS]
    for title, group in pairs:
        first_seen: dict[str, tuple[int, int]] = {}
        for number, text in enumerate(lines, start=1):
            for label, pattern in group.items():
                match = re.search(pattern, text)
                if match and label not in first_seen:
                    first_seen[label] = (number, match.start() + 1)
        if len(first_seen) > 1:
            detail = "、".join(f"「{label}」({pos[0]} 行目)" for label, pos in first_seen.items())
            line, column = min(first_seen.values())
            findings.append(Finding(line, column, f"{title}が混在している: {detail}"))
    return findings


def check(text: str) -> list[Finding]:
    """文章 text を検査し、検出結果を位置の順に返す。"""
    lines = text.splitlines()
    findings: list[Finding] = []
    for number, line in enumerate(lines, start=1):
        findings += check_line(number, line)
    findings += check_mixture(lines)
    return sorted(findings, key=lambda f: (f.line, f.column))


SAMPLE = """\
組版ソフトをサーバーで動かす時は、フォントの導入が必要である。
Ｐｙｔｈｏｎのスクリプトでｶﾀｶﾅを含む文章を処理し、結果をサーバに保存する。
処理時間は10〜20秒程度である。すべてのページを処理できるが、全ての図は対象外とする。
"""


def main(argv: list[str]) -> None:
    if len(argv) > 1:
        with open(argv[1], encoding="utf-8") as f:
            text = f.read()
    else:
        # 標準入力が空（またはターミナル）なら、組み込みの例文を検査する。
        text = "" if sys.stdin.isatty() else sys.stdin.read()
        text = text or SAMPLE
    for finding in check(text):
        print(finding)


if __name__ == "__main__":
    main(sys.argv)
