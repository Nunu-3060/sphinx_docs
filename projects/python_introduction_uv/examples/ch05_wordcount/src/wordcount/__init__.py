"""テキストファイルの単語数を数え、上位の単語を表で表示するコマンドである。

実行方法（このプロジェクトのフォルダーで実行する）::

    uv run wordcount sample.txt
    uv run wordcount sample.txt --limit 5
"""

import argparse
from pathlib import Path

from rich.console import Console
from rich.table import Table

from wordcount.core import count_words, top_words


def build_parser() -> argparse.ArgumentParser:
    """コマンドライン引数の解析器を作る。"""
    parser = argparse.ArgumentParser(prog="wordcount", description="単語の出現回数を数える")
    parser.add_argument("path", type=Path, help="対象のテキストファイル")
    parser.add_argument("--limit", type=int, default=10, help="表示する単語の数（既定値: 10）")
    return parser


def main() -> None:
    """コマンドの入り口。pyproject.toml の [project.scripts] から呼ばれる。"""
    args = build_parser().parse_args()
    path: Path = args.path
    limit: int = args.limit

    text = path.read_text(encoding="utf-8")
    counter = count_words(text)

    table = Table(title=f"{path.name}（{counter.total()} 語）")
    table.add_column("順位", justify="right")
    table.add_column("単語")
    table.add_column("回数", justify="right")
    for rank, (word, count) in enumerate(top_words(counter, limit), start=1):
        table.add_row(str(rank), word, str(count))

    Console().print(table)
