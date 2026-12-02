# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "httpx>=0.29.0",
#     "rich>=15.0.0",
# ]
# ///
"""PyPI に公開されているパッケージの最新バージョンを調べて表示するスクリプトである。

先頭の「# /// script」から「# ///」までがインラインスクリプトメタデータ（PEP 723）である。
uv run はこの部分を読み、httpx と rich が入った一時的な環境を用意してから実行する。

実行方法::

    uv run pypi_latest.py
    uv run pypi_latest.py requests numpy
"""

import sys

import httpx
from rich.console import Console
from rich.table import Table

PYPI_URL = "https://pypi.org/pypi/{name}/json"
DEFAULT_PACKAGES = ["uv", "ruff", "httpx", "rich"]


def fetch_latest_version(client: httpx.Client, name: str) -> str:
    """PyPI の JSON API から、パッケージの最新バージョンを取得する。"""
    response = client.get(PYPI_URL.format(name=name))
    if response.status_code == httpx.codes.NOT_FOUND:
        return "(見つからない)"
    response.raise_for_status()
    data: dict[str, dict[str, str]] = response.json()
    return data["info"]["version"]


def main(names: list[str]) -> None:
    """指定されたパッケージの最新バージョンを表にして表示する。"""
    table = Table(title="PyPI の最新バージョン")
    table.add_column("パッケージ")
    table.add_column("バージョン", justify="right")
    with httpx.Client(timeout=10.0) as client:
        for name in names:
            table.add_row(name, fetch_latest_version(client, name))
    Console().print(table)


if __name__ == "__main__":
    main(sys.argv[1:] or DEFAULT_PACKAGES)
