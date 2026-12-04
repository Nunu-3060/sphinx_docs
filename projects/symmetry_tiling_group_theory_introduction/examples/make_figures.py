"""本文で使う図と動画を、各章のサンプルから生成する.

各章のサンプル（ch*.py）のうち、関数 make_figures(images, videos) を持つものを
順に実行する。図は ../source/images に、動画は ../source/_static/videos に書き出す。

使い方（examples フォルダーで実行する）::

    python make_figures.py              # すべての章の図と動画を作る
    python make_figures.py ch08 ch10    # 指定した章（ファイル名の先頭）だけ作る
    python make_figures.py --no-video   # 動画を作らない（時間を短くする）
"""

import argparse
import importlib
import os
import sys
import time
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # 画面を持たないバックエンドで描画する

import plot_utils  # noqa: E402

HERE = Path(__file__).resolve().parent
IMAGES = HERE.parent / "source" / "images"
VIDEOS = HERE.parent / "source" / "_static" / "videos"


def main() -> None:
    """コマンドライン引数を解釈し、図と動画を生成する."""
    parser = argparse.ArgumentParser(description="本文で使う図と動画を生成する")
    parser.add_argument("chapters", nargs="*", help="対象の章（例: ch08）。省略するとすべて")
    parser.add_argument("--no-video", action="store_true", help="動画を作らない")
    args = parser.parse_args()
    if args.no_video:
        os.environ[plot_utils.NO_VIDEO_ENV] = "1"

    sys.dont_write_bytecode = True  # examples に __pycache__ を作らない
    sys.path.insert(0, str(HERE))
    plot_utils.setup_font()
    paths = sorted(HERE.glob("ch*.py"))
    if args.chapters:
        paths = [p for p in paths if any(p.stem.startswith(c) for c in args.chapters)]
    for path in paths:
        module = importlib.import_module(path.stem)
        if not hasattr(module, "make_figures"):
            continue
        start = time.perf_counter()
        module.make_figures(IMAGES, VIDEOS)
        print(f"{path.name}: {time.perf_counter() - start:.1f} 秒")


if __name__ == "__main__":
    main()
