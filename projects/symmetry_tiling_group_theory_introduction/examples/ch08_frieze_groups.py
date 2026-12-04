"""第 8 章 7 種類のフリーズ群の模様を描く.

同じモチーフ（文字 F の形）に、各フリーズ群の変換を作用させて帯状の模様を作る。
対称要素（鏡映の軸・映進の軸・回転の中心）を描き込んだ図も作る。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import plot_utils
from frieze import (FRIEZE_GROUPS, MOTIF, STRIP_HALF_WIDTH, FriezeGroup, draw_symmetry_elements,
                    find_symmetry_elements, frieze_polygons, frieze_translations)
from symmetry import apply, reflection, rotation

# 描く範囲（周期 1 の何周期分か）
X_RANGE = (-0.25, 6.25)


def draw_frieze(ax: Axes, group: FriezeGroup, elements: bool = False) -> None:
    """フリーズ群 group の模様を描く. elements が True なら対称要素も描く."""
    w = STRIP_HALF_WIDTH
    ax.fill_between(X_RANGE, -w, w, color="0.95", zorder=0)
    ax.plot(X_RANGE, [w, w], color="0.6", linewidth=0.8)
    ax.plot(X_RANGE, [-w, -w], color="0.6", linewidth=0.8)
    alpha = 0.45 if elements else 1.0
    for points, c in frieze_polygons(group, (-1, 7)):
        plot_utils.draw_polygon(ax, points, facecolor=plot_utils.PALETTE[c], alpha=alpha, linewidth=0.6)
    if elements:
        found = find_symmetry_elements(group.ops, frieze_translations(10), (X_RANGE[0], X_RANGE[1], -w, w))
        draw_symmetry_elements(ax, found, marker_size=0.07)
    plot_utils.setup_plane(ax, X_RANGE, (-w - 0.05, w + 0.05))


def create_frieze_figure(elements: bool) -> Figure:
    """7 種類のフリーズ群の模様を縦に並べた図を返す."""
    fig, axes = plt.subplots(len(FRIEZE_GROUPS), 1, figsize=(8.0, 9.0))
    for ax, group in zip(axes, FRIEZE_GROUPS.values()):
        draw_frieze(ax, group, elements)
        ax.text(X_RANGE[0] - 0.15, 0.0, f"{group.name}\n{group.orbifold}\n{group.nickname}", ha="right",
                va="center", fontsize=10)
    fig.subplots_adjust(left=0.17, right=0.99, top=0.99, bottom=0.01, hspace=0.25)
    return fig


def create_linear_parts_figure() -> Figure:
    """帯を保つ 4 つの線形部分（恒等変換・水平な鏡映・垂直な鏡映・2 回回転）を F に作用させた図を返す."""
    parts = [
        ("恒等変換 $I$", np.eye(3)),
        ("水平な軸の鏡映 $H$", reflection(0.0)),
        ("垂直な軸の鏡映 $V$", reflection(np.pi / 2.0)),
        ("2 回回転 $R$", rotation(np.pi)),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(8.0, 2.4))
    for i, (ax, (title, m)) in enumerate(zip(axes, parts)):
        ax.axhline(0.0, color="0.75", linewidth=0.8)
        ax.axvline(0.0, color="0.75", linewidth=0.8)
        plot_utils.draw_polygon(ax, MOTIF * 0.8, facecolor="none", edgecolor="0.6", linewidth=0.8)
        plot_utils.draw_polygon(ax, apply(m, MOTIF * 0.8), facecolor=plot_utils.PALETTE[i])
        plot_utils.setup_plane(ax, (-1.1, 1.1), (-1.1, 1.1), title)
    fig.tight_layout()
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を書き出す."""
    plot_utils.save_figure(create_frieze_figure(False), images / "ch08_frieze_7.svg")
    plot_utils.save_figure(create_frieze_figure(True), images / "ch08_frieze_7_elements.svg")
    plot_utils.save_figure(create_linear_parts_figure(), images / "ch08_linear_parts.svg")


def main() -> None:
    """対称要素を描き込んだ 7 種類のフリーズ模様を表示する."""
    plot_utils.setup_font()
    create_frieze_figure(True)
    plt.show()


if __name__ == "__main__":
    main()
