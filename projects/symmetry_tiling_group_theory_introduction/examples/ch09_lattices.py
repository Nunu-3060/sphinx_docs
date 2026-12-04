"""第 9 章 格子と基本平行四辺形、平面のブラベー格子 5 種類を描く."""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import plot_utils
from frieze import draw_symmetry_elements
from tiling import Points, lattice_offsets
from wallpaper import WALLPAPER_GROUPS, wallpaper_elements

Vector = tuple[float, float]


def draw_lattice_points(ax: Axes, a: Vector, b: Vector, n: int = 8, size: float = 12.0) -> None:
    """基本ベクトル a、b の格子の点を描く."""
    points = lattice_offsets(a, b, n)
    ax.scatter(points[:, 0], points[:, 1], s=size, color="0.15", edgecolors="white", linewidths=0.6, zorder=7)


def draw_vector(ax: Axes, start: Vector, vector: Vector, color: str) -> None:
    """start から vector だけ伸びる矢印を描く."""
    ax.annotate("", xy=(start[0] + vector[0], start[1] + vector[1]), xytext=start,
                arrowprops={"arrowstyle": "-|>", "color": color, "linewidth": 1.8}, zorder=5)


def parallelogram(a: Vector, b: Vector, origin: Vector = (0.0, 0.0)) -> Points:
    """origin を頂点とし、a、b が張る平行四辺形の頂点を返す."""
    o = np.array(origin)
    result: Points = np.array([o, o + a, o + np.add(a, b), o + b])
    return result


def create_bases_figure() -> Figure:
    """同じ格子に対して、基本ベクトルの選び方がいくつもあることを示す図を返す."""
    a = (1.0, 0.0)
    b = (0.35, 0.8)
    cases = [
        ("$\\mathbf{a}$, $\\mathbf{b}$", a, b, True),
        ("$\\mathbf{a}$, $\\mathbf{a}+\\mathbf{b}$", a, (a[0] + b[0], a[1] + b[1]), True),
        ("$\\mathbf{a}+\\mathbf{b}$, $2\\mathbf{a}+\\mathbf{b}$", (a[0] + b[0], a[1] + b[1]),
         (2 * a[0] + b[0], 2 * a[1] + b[1]), True),
        ("$2\\mathbf{a}$, $\\mathbf{b}$（基本ベクトルではない）", (2 * a[0], 2 * a[1]), b, False),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(11.0, 2.8))
    for i, (ax, (title, u, v, ok)) in enumerate(zip(axes, cases)):
        color = plot_utils.PALETTE[i] if ok else plot_utils.PALETTE[5]
        plot_utils.draw_polygon(ax, parallelogram(u, v), facecolor=color, alpha=0.3, edgecolor=color,
                                linewidth=1.2)
        draw_lattice_points(ax, a, b)
        draw_vector(ax, (0.0, 0.0), u, color)
        draw_vector(ax, (0.0, 0.0), v, color)
        plot_utils.setup_plane(ax, (-0.5, 3.3), (-0.5, 1.9))
        ax.set_title(title, fontsize=10)
    fig.tight_layout()
    return fig


# ブラベー格子と、その格子自身の対称変換群（格子点にモチーフを置いた模様の壁紙群）
BRAVAIS = [
    ("斜方格子", "p2"),
    ("長方格子", "pmm"),
    ("面心長方格子", "cmm"),
    ("正方格子", "p4m"),
    ("六方格子", "p6m"),
]


def create_bravais_figure() -> Figure:
    """平面のブラベー格子 5 種類と、それぞれの格子の対称要素を描いた図を返す."""
    fig, axes = plt.subplots(1, 5, figsize=(12.0, 3.3))
    for ax, (name, group_name) in zip(axes, BRAVAIS):
        group = WALLPAPER_GROUPS[group_name]
        a, b = group.basis
        window = (-0.6, 1.9, -0.6, 1.9)
        draw_symmetry_elements(ax, wallpaper_elements(group, window), marker_size=0.035, linewidth=0.7)
        plot_utils.draw_polygon(ax, parallelogram(a, b), facecolor=plot_utils.PALETTE[0], alpha=0.25,
                                edgecolor=plot_utils.PALETTE[0], linewidth=1.2, zorder=3)
        if group_name == "cmm":
            # 面心長方格子は、中心の格子点を使うと菱形の基本平行四辺形も選べる
            half = (0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]))
            rhombus = parallelogram(half, (half[0], -half[1]), origin=half)
            plot_utils.draw_polygon(ax, rhombus, facecolor="none", edgecolor=plot_utils.PALETTE[2],
                                    linewidth=1.5, zorder=3)
            draw_lattice_points(ax, a, b, size=16.0)
            draw_lattice_points(ax, half, (half[0], -half[1]), size=16.0)
        else:
            draw_lattice_points(ax, a, b, size=16.0)
        plot_utils.setup_plane(ax, window[:2], window[2:], f"{name}\n（{group_name}）")
    fig.tight_layout()
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を書き出す."""
    plot_utils.save_figure(create_bases_figure(), images / "ch09_lattice_bases.svg")
    plot_utils.save_figure(create_bravais_figure(), images / "ch09_bravais.svg")


def main() -> None:
    """ブラベー格子の図を表示する."""
    plot_utils.setup_font()
    create_bravais_figure()
    plt.show()


if __name__ == "__main__":
    main()
