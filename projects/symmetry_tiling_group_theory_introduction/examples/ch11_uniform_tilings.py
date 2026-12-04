"""正則タイリング 3 種類とアルキメデスタイリング 8 種類を描き、頂点配置を確かめる（第 11 章）.

各タイリングは、格子の基本ベクトルと、基本平行四辺形の中の多角形（モチーフ）で
定義してある（polytiles.py）。モチーフを格子の平行移動で並べてパッチを作り、
次の 2 点を確かめる。

* モチーフの面積の和が、基本平行四辺形の面積に等しい（すき間も重なりもない）
* 原点付近のすべての頂点で、頂点配置が名前のとおりで、内角の和が 360° になる
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import plot_utils
from polytiles import ARCHIMEDEAN, REGULAR, check_tiling, make_patch

# 多角形の辺数ごとの色
SIDE_COLORS = {3: plot_utils.PALETTE[4], 4: plot_utils.PALETTE[1], 6: plot_utils.PALETTE[2],
               8: plot_utils.PALETTE[3], 12: plot_utils.PALETTE[0]}

# 各タイリングの対称変換群（壁紙群の国際記法）
SYMMETRY = {
    "3.3.3.3.3.3": "p6m", "4.4.4.4": "p4m", "6.6.6": "p6m",
    "3.12.12": "p6m", "4.6.12": "p6m", "4.8.8": "p4m", "3.6.3.6": "p6m",
    "3.4.6.4": "p6m", "3.3.3.4.4": "cmm", "3.3.4.3.4": "p4g", "3.3.3.3.6": "p6",
}


def draw_tiling(ax: Axes, name: str, half_width: float = 3.5) -> None:
    """頂点配置 name のタイリングを、原点を中心とする範囲に描く."""
    for poly in make_patch(name, 5):
        if abs(poly[:, 0]).min() > half_width + 1 or abs(poly[:, 1]).min() > half_width + 1:
            continue  # 表示範囲から遠い多角形は描かない（ファイルを小さくするため）
        plot_utils.draw_polygon(ax, poly, facecolor=SIDE_COLORS[len(poly)], linewidth=0.6)
    plot_utils.setup_plane(ax, (-half_width, half_width), (-half_width * 0.75, half_width * 0.75))
    ax.set_title(name, fontsize=10)


def create_regular_figure() -> Figure:
    """正則タイリング 3 種類の図を作る."""
    fig, axes = plt.subplots(1, 3, figsize=(9.0, 2.6))
    for ax, name in zip(axes, REGULAR):
        draw_tiling(ax, name)
    return fig


def create_archimedean_figure() -> Figure:
    """アルキメデスタイリング 8 種類の図を作る."""
    fig, axes = plt.subplots(2, 4, figsize=(10.0, 4.4))
    for ax, name in zip(axes.ravel(), ARCHIMEDEAN):
        draw_tiling(ax, name, half_width=4.5)
    return fig


def create_terms_figure() -> Figure:
    """辺どうしで合わせたタイリングと、そうでないタイリング（れんが積み）を比べる図を作る."""
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.8))
    for ax, shift, title in ((axes[0], 0.0, "辺どうしで合わせたタイリング"), (axes[1], 0.5, "辺どうしで合わせていないタイリング")):
        for j in range(-3, 4):
            for i in range(-4, 5):
                x0 = i + (shift if j % 2 else 0.0)
                color = plot_utils.PALETTE[1] if (i + j) % 2 else plot_utils.PALETTE[4]
                plot_utils.draw_polygon(ax, [[x0, j], [x0 + 1, j], [x0 + 1, j + 1], [x0, j + 1]], facecolor=color)
        plot_utils.setup_plane(ax, (-2.0, 2.0), (-1.5, 1.5), title=title)
    # 左の図に、頂点・辺・タイルの名前を書き込む
    ax = axes[0]
    ax.plot([0.0], [0.0], "o", color="black", markersize=5, zorder=6)
    ax.annotate("頂点", (0.0, 0.0), (-1.6, -1.25), fontsize=9, arrowprops={"arrowstyle": "->"},
                bbox={"boxstyle": "round", "fc": "white"})
    ax.plot([1.0, 1.0], [0.0, 1.0], color="black", linewidth=2.5, zorder=6)
    ax.annotate("辺", (1.0, 0.5), (1.45, 1.2), fontsize=9, arrowprops={"arrowstyle": "->"},
                bbox={"boxstyle": "round", "fc": "white"})
    ax.text(-0.5, 0.5, "タイル", ha="center", va="center", fontsize=9, bbox={"boxstyle": "round", "fc": "white"})
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を作る."""
    plot_utils.save_figure(create_terms_figure(), images / "ch11_terms.svg")
    plot_utils.save_figure(create_regular_figure(), images / "ch11_regular.svg")
    plot_utils.save_figure(create_archimedean_figure(), images / "ch11_archimedean.svg")


def main() -> None:
    """11 種類のタイリングを検査して結果を表示し、アルキメデスタイリングの図を表示する."""
    print(f"{'頂点配置':12s} {'面積':4s} {'頂点配置':6s} 対称変換群")
    for name in REGULAR + ARCHIMEDEAN:
        area_ok, config_ok = check_tiling(name)
        print(f"{name:12s} {'○' if area_ok else '×':4s} {'○' if config_ok else '×':6s} {SYMMETRY[name]}")
    plot_utils.setup_font()
    create_archimedean_figure()
    plt.show()


if __name__ == "__main__":
    main()
