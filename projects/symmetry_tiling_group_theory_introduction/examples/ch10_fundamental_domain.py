"""第 10 章・付録 B 壁紙群の基本領域を描き、その正しさを確かめる.

* report()：17 種類の壁紙群について、変換の代表が群になっていること（閉じていること）と、
  基本領域の像が平面をすき間なく重なりなく覆うことを、乱数で選んだ点で確かめる。
* 図：p4m の模様と基本領域、基本領域の像による平面の分割、付録 B の各群の基本領域。
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import plot_utils
from ch10_wallpaper_patterns import draw_wallpaper
from frieze import MOTIF, draw_symmetry_elements, linear_classes
from symmetry import apply, compose, translation
from wallpaper import (WALLPAPER_COLORS, WALLPAPER_GROUPS, WallpaperGroup, cartesian_ops, cell_cartesian, check_domain,
                       check_group, domain_cartesian, lattice_vectors, motif_transform, wallpaper_elements)


def draw_domain_images(ax: Axes, group: WallpaperGroup, window: tuple[float, float, float, float]) -> None:
    """基本領域の像を、変換の線形部分ごとの色で塗り分けて描く."""
    domain = domain_cartesian(group)
    ops = cartesian_ops(group)
    classes = linear_classes(ops)
    for t in lattice_vectors(group, 4):
        for g, c in zip(ops, classes):
            image = apply(compose(translation(float(t[0]), float(t[1])), g), domain)
            plot_utils.draw_polygon(ax, image, facecolor=WALLPAPER_COLORS[c], alpha=0.55, edgecolor="0.3",
                                    linewidth=0.6)
    plot_utils.setup_plane(ax, window[:2], window[2:])


def create_figure() -> Figure:
    """p4m の模様と単位胞・基本領域（左）と、基本領域の像による平面の分割（右）の図を返す."""
    group = WALLPAPER_GROUPS["p4m"]
    window = (-0.6, 2.1, -0.6, 2.1)
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 4.2))
    draw_wallpaper(axes[0], group, window, cell=True)
    plot_utils.draw_polygon(axes[0], domain_cartesian(group), facecolor="#000000", alpha=0.18,
                            edgecolor="black", linewidth=1.8, zorder=5)
    axes[0].set_title("(a) 模様、単位胞（灰色の線）、基本領域（灰色の三角形）")
    draw_domain_images(axes[1], group, window)
    plot_utils.draw_polygon(axes[1], domain_cartesian(group), facecolor="none", edgecolor="black",
                            linewidth=1.8, zorder=5)
    axes[1].set_title("(b) 基本領域の像による平面の分割")
    fig.tight_layout()
    return fig


def create_domain_figure(group: WallpaperGroup) -> Figure:
    """付録 B に載せる、単位胞・基本領域・対称要素の小さな図を返す."""
    cell = cell_cartesian(group)
    xmin, ymin = cell.min(axis=0) - 0.12
    xmax, ymax = cell.max(axis=0) + 0.12
    fig, ax = plt.subplots(figsize=(1.9, 1.9 * (ymax - ymin) / (xmax - xmin)))
    plot_utils.draw_polygon(ax, cell, facecolor="0.96", edgecolor="0.4", linewidth=0.8, zorder=0)
    plot_utils.draw_polygon(ax, domain_cartesian(group), facecolor=WALLPAPER_COLORS[0], alpha=0.35,
                            edgecolor=WALLPAPER_COLORS[0], linewidth=1.0, zorder=1)
    plot_utils.draw_polygon(ax, apply(motif_transform(group), MOTIF), facecolor=WALLPAPER_COLORS[0],
                            linewidth=0.4, zorder=2)
    elements = wallpaper_elements(group, (float(xmin), float(xmax), float(ymin), float(ymax)))
    draw_symmetry_elements(ax, elements, marker_size=0.045, linewidth=0.9)
    plot_utils.setup_plane(ax, (float(xmin), float(xmax)), (float(ymin), float(ymax)))
    return fig


def report() -> None:
    """17 種類の壁紙群について、群になっていることと基本領域の正しさを確かめた結果を表示する."""
    print("群     代表の数  閉じている  覆われない点  重なる点")
    for group in WALLPAPER_GROUPS.values():
        missing, overlap = check_domain(group)
        print(f"{group.name:5s}  {len(group.ops):8d}  {str(check_group(group)):10s}  {missing:12d}  {overlap:8d}")


def make_figures(images: Path, videos: Path) -> None:
    """本文と付録 B で使う図を書き出す."""
    plot_utils.save_figure(create_figure(), images / "ch10_fundamental_domain.svg")
    for group in WALLPAPER_GROUPS.values():
        plot_utils.save_figure(create_domain_figure(group), images / f"ch10_fd_{group.name}.svg")


def main() -> None:
    """確認の結果を表示し、p4m の基本領域の図を表示する."""
    plot_utils.setup_font()
    report()
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
