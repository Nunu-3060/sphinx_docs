"""第 10 章 17 種類の壁紙群の模様を描く.

同じモチーフ（文字 F の形）を各群の基本領域に置き、群のすべての変換を作用させて
模様を作る。対称要素（鏡映の軸・映進の軸・回転の中心）を描き込んだ図と、
WebGL デモ（glsl/wallpaper.frag）の代わりに表示する静止画も作る。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import plot_utils
from frieze import draw_symmetry_elements
from wallpaper import WALLPAPER_COLORS, WALLPAPER_GROUPS, WallpaperGroup, cell_cartesian, wallpaper_elements, \
    wallpaper_polygons

Window = tuple[float, float, float, float]


def draw_wallpaper(ax: Axes, group: WallpaperGroup, window: Window, elements: bool = False, cell: bool = False,
                   color: bool = True, n: int = 5) -> None:
    """壁紙群 group の模様を、範囲 window = (xmin, xmax, ymin, ymax) に描く.

    elements が True なら対称要素を、cell が True なら単位胞の境界を重ねて描く。
    color が True なら変換の線形部分ごとに色を変え、False なら 1 色で塗る。
    """
    xmin, xmax, ymin, ymax = window
    alpha = 0.4 if elements else 1.0
    for points, c in wallpaper_polygons(group, n):
        # 表示範囲と重ならない像は描かない（ファイルを小さくするため）
        if (points[:, 0].max() < xmin or points[:, 0].min() > xmax
                or points[:, 1].max() < ymin or points[:, 1].min() > ymax):
            continue
        face = WALLPAPER_COLORS[c] if color else WALLPAPER_COLORS[0]
        plot_utils.draw_polygon(ax, points, facecolor=face, alpha=alpha, linewidth=0.5)
    if cell:
        a = np.array(group.basis[0])
        b = np.array(group.basis[1])
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                plot_utils.draw_polygon(ax, cell_cartesian(group) + i * a + j * b, facecolor="none",
                                        edgecolor="0.45", linewidth=0.8, zorder=4)
    if elements:
        draw_symmetry_elements(ax, wallpaper_elements(group, window), marker_size=0.06, linewidth=1.0)
    plot_utils.setup_plane(ax, (xmin, xmax), (ymin, ymax))


def create_figure(elements: bool) -> Figure:
    """17 種類の壁紙群の模様を並べた図を返す."""
    fig, axes = plt.subplots(4, 5, figsize=(10.0, 8.6))
    for ax in axes.ravel():
        ax.axis("off")
    for ax, group in zip(axes.ravel(), WALLPAPER_GROUPS.values()):
        draw_wallpaper(ax, group, (-0.6, 1.9, -0.6, 1.9), elements=elements)
        ax.set_title(f"{group.name}（{group.orbifold}）", fontsize=11)
    fig.tight_layout()
    return fig


def create_demo_fallback() -> Figure:
    """WebGL デモの初期状態（p4g、色分けあり）と同じ範囲の模様の図を返す."""
    fig, ax = plt.subplots(figsize=(7.5, 4.0))
    fig.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
    draw_wallpaper(ax, WALLPAPER_GROUPS["p4g"], (-3.75, 3.75, -2.0, 2.0), n=6)
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を書き出す."""
    plot_utils.save_figure(create_figure(False), images / "ch10_wallpaper_17.svg")
    plot_utils.save_figure(create_figure(True), images / "ch10_wallpaper_17_elements.svg")
    plot_utils.save_figure(create_demo_fallback(), images / "ch10_wallpaper_demo.png", dpi=100)


def main() -> None:
    """対称要素を描き込んだ 17 種類の壁紙模様を表示する."""
    plot_utils.setup_font()
    create_figure(True)
    plt.show()


if __name__ == "__main__":
    main()
