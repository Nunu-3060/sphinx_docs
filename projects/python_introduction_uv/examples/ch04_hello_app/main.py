"""uv init --no-package で作成した最小のアプリケーションである。

実行方法（このフォルダーで実行する）::

    uv run main.py
"""

import sys


def main() -> None:
    """あいさつと、実行中の Python のバージョンを表示する。"""
    print("Hello from ch04-hello-app!")
    print(f"Python {sys.version.split()[0]} ({sys.executable})")


if __name__ == "__main__":
    main()
