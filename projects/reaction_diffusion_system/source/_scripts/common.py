"""図の生成スクリプトで共通に使う関数。

各スクリプトは次のように実行する（conf.py がビルドのたびに呼び出す）。

    python <スクリプト> <出力先のフォルダ>

出力先には <スクリプト名>/ というフォルダを作り、その中に図や動画を保存する。
examples のモジュールを import できるよう、conf.py は PYTHONPATH に examples を加えて実行する。
"""

from __future__ import annotations

import sys
from collections.abc import Sequence
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from PIL import Image  # noqa: E402

from laplacian import FloatArray  # noqa: E402

__all__ = ["FloatArray", "image_panels", "log", "output_dir", "plt", "save", "write_table"]

plt.rcParams["font.family"] = ["Meiryo", "Yu Gothic", "MS Gothic", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["figure.dpi"] = 100
plt.rcParams["savefig.dpi"] = 100
plt.rcParams["axes.grid"] = False


def output_dir(script: str) -> Path:
    """出力先のフォルダ（<引数>/<スクリプト名>）を作って返す。"""
    base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "_generated"
    path = base / Path(script).stem
    path.mkdir(parents=True, exist_ok=True)
    return path


def save(fig: Figure, path: Path) -> None:
    """図を PNG で保存して閉じる。

    ファイルが大きいときは 256 色に減色して保存し直し、ビルド結果の容量を抑える。
    """
    fig.savefig(path, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)
    if path.stat().st_size > 120_000:
        with Image.open(path) as image:
            reduced = image.convert("RGB").quantize(colors=256)
        reduced.save(path, optimize=True)


def image_panels(fields: Sequence[FloatArray], titles: Sequence[str], path: Path, cmap: str = "viridis",
                 columns: int | None = None, size: float = 2.4, vmin: float | None = None,
                 vmax: float | None = None) -> None:
    """2 次元の配列を並べ、それぞれに題を付けた図を保存する。"""
    count = len(fields)
    cols = columns or count
    rows = (count + cols - 1) // cols
    lines = max(len(title.splitlines()) or 1 for title in titles)
    fig, axes = plt.subplots(rows, cols, figsize=(size * cols, (size + 0.3 * lines) * rows), squeeze=False)
    for ax in axes.flat:
        ax.set_axis_off()
    for ax, field, title in zip(axes.flat, fields, titles):
        ax.imshow(field, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
        ax.set_title(title, fontsize=10)
    fig.tight_layout()
    save(fig, path)


def write_table(path: Path, header: Sequence[str], rows: Sequence[Sequence[str]], caption: str = "") -> None:
    """計算結果の表を、rst の list-table として書き出す（本文から include する）。

    拡張子は .inc とし、Sphinx が独立した文書として扱わないようにする。
    """
    lines = [f".. list-table:: {caption}".rstrip(), "   :header-rows: 1", ""]
    for row in [list(header), *[list(r) for r in rows]]:
        lines.append(f"   * - {row[0]}")
        lines.extend(f"     - {cell}" for cell in row[1:])
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def log(message: str) -> None:
    """進み具合を表示する（conf.py がビルドのログに転記する）。"""
    print(message, flush=True)
