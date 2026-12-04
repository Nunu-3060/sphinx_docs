"""第 1 章：身の回りの対称性を持つ図形（雪の結晶、和柄の文様、3 種類の対称性）を描く.

* 雪の結晶は、枝の半分だけを描き、二面体群 D6 の 12 個の変換を作用させて作る。
* 和柄（麻の葉・青海波・市松・七宝）は、基本となる図形を格子の点へ平行移動して並べる。

実行すると図を画面に表示する。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Circle, Rectangle, Wedge
from numpy.typing import NDArray

import plot_utils
import symmetry as sym

# 枝の上半分を表す折れ線の一覧（x 軸の正の向きに伸びる枝。x 軸に関する鏡映で下半分を作る）
HALF_BRANCH = [
    np.array([[0.0, 0.0], [1.0, 0.0]]),                 # 幹
    np.array([[0.30, 0.0], [0.45, 0.15]]),              # 小枝 1
    np.array([[0.55, 0.0], [0.75, 0.20]]),              # 小枝 2
    np.array([[0.75, 0.20], [0.80, 0.15]]),             # 小枝 2 の先
    np.array([[0.80, 0.0], [0.90, 0.10]]),              # 小枝 3
    np.array([[0.15, 0.0], [0.15, 0.06], [0.22, 0.0]]),  # 中心近くの飾り
]


def snowflake_lines() -> list[NDArray[np.float64]]:
    """枝の上半分に D6 の 12 個の変換を作用させ、雪の結晶全体の折れ線の一覧を返す."""
    d6 = sym.generate_group([sym.rotation(math.pi / 3.0), sym.reflection(0.0)])
    return [sym.apply(g, line) for g in d6 for line in HALF_BRANCH]


def draw_snowflake(ax: Axes) -> None:
    """雪の結晶を描く."""
    for line in snowflake_lines():
        ax.plot(line[:, 0], line[:, 1], color=plot_utils.PALETTE[0], linewidth=2.0, solid_capstyle="round")
    plot_utils.setup_plane(ax, (-1.1, 1.1), (-1.1, 1.1))


def draw_asanoha(ax: Axes, n: int = 4) -> None:
    """麻の葉：正三角形の格子の各三角形に、重心から 3 つの頂点へ線を引いた文様."""
    a = np.array([1.0, 0.0])
    b = np.array([0.5, math.sqrt(3.0) / 2.0])
    ax.add_patch(Rectangle((-0.2, -0.2), 2.4, 2.4, facecolor="#1F3A5F", zorder=0))
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            o = i * a + j * b
            for tri in ([o, o + a, o + b], [o + a, o + a + b, o + b]):
                pts = np.array(tri + [tri[0]])
                ax.plot(pts[:, 0], pts[:, 1], color="white", linewidth=1.0)
                g = np.mean(np.array(tri), axis=0)
                for v in tri:
                    ax.plot([g[0], v[0]], [g[1], v[1]], color="white", linewidth=1.0)
    plot_utils.setup_plane(ax, (0.0, 2.0), (0.0, 2.0), "麻の葉")


def draw_seigaiha(ax: Axes, r: float = 0.5) -> None:
    """青海波：同心円を重ねた半円を、半分ずつずらして段に並べた文様（上の段から順に描いて重ねる）."""
    rows = range(12, -3, -1)
    for row in rows:
        y = row * r / 2.0
        for i in range(-2, 4):
            x = i * 2.0 * r + (row % 2) * r
            for k, radius in enumerate(np.linspace(r, r * 0.25, 4)):
                color = "#2B5D8A" if k % 2 == 0 else "white"
                ax.add_patch(Wedge((x, y), radius, 0.0, 180.0, facecolor=color, edgecolor="#2B5D8A",
                                   linewidth=0.8, zorder=20 - row))
    plot_utils.setup_plane(ax, (0.0, 2.0), (0.0, 2.0), "青海波")


def draw_ichimatsu(ax: Axes, n: int = 6) -> None:
    """市松：2 色の正方形を交互に並べた文様."""
    size = 2.0 / n
    for i in range(n):
        for j in range(n):
            color = "#2E4E3F" if (i + j) % 2 == 0 else "#E8E2CF"
            ax.add_patch(Rectangle((i * size, j * size), size, size, facecolor=color, edgecolor="none"))
    plot_utils.setup_plane(ax, (0.0, 2.0), (0.0, 2.0), "市松")


def draw_shippo(ax: Axes, spacing: float = 0.5) -> None:
    """七宝：正方格子の各点を中心とし、隣の 4 つの円と重なる円を並べた文様."""
    ax.add_patch(Rectangle((0.0, 0.0), 2.0, 2.0, facecolor="#F3E3B5", zorder=0))
    radius = spacing / math.sqrt(2.0)
    for i in range(-1, 6):
        for j in range(-1, 6):
            ax.add_patch(Circle((i * spacing, j * spacing), radius, facecolor="none", edgecolor="#9C3D2E",
                                linewidth=1.4))
    plot_utils.setup_plane(ax, (0.0, 2.0), (0.0, 2.0), "七宝")


# 左右対称でも回転対称でもない図形（旗の形）
FLAG = np.array([[0.0, 0.0], [0.12, 0.0], [0.12, 0.55], [0.5, 0.75], [0.12, 0.95], [0.0, 0.95]])


def create_wagara_figure() -> Figure:
    """和柄 4 種類を並べた図を作る."""
    fig, axes = plt.subplots(1, 4, figsize=(10.0, 2.9))
    draw_asanoha(axes[0])
    draw_seigaiha(axes[1])
    draw_ichimatsu(axes[2])
    draw_shippo(axes[3])
    for ax in axes:
        ax.set_xlim(0.0, 2.0)
        ax.set_ylim(0.0, 2.0)
    return fig


def create_symmetry_types_figure() -> Figure:
    """左右対称・回転対称・並進対称の例を並べた図を作る."""
    fig, axes = plt.subplots(1, 3, figsize=(10.0, 3.2))
    # 左右対称：旗を縦の軸（y 軸）で鏡映したものと組み合わせる
    ax = axes[0]
    base = FLAG + np.array([0.05, -0.45])
    plot_utils.draw_polygon(ax, base, facecolor=plot_utils.PALETTE[0])
    plot_utils.draw_polygon(ax, sym.apply(sym.reflection(math.pi / 2.0), base), facecolor=plot_utils.PALETTE[1])
    plot_utils.draw_mirror(ax, (0.0, -0.75), (0.0, 0.75))
    plot_utils.setup_plane(ax, (-0.9, 0.9), (-0.8, 0.8), "左右対称（鏡映）")
    # 回転対称：旗に 90° の回転を 0〜3 回施す
    ax = axes[1]
    for k in range(4):
        plot_utils.draw_polygon(ax, sym.apply(sym.rotation(k * math.pi / 2.0), FLAG + np.array([0.08, 0.0])),
                                facecolor=plot_utils.PALETTE[k])
    ax.plot(0.0, 0.0, "o", color="black", markersize=4)
    plot_utils.setup_plane(ax, (-1.0, 1.0), (-1.0, 1.0), "回転対称（4 回回転）")
    # 並進対称：旗を一定の間隔で平行移動して並べる（本来は両側に無限に続く）
    ax = axes[2]
    for k in range(-3, 4):
        plot_utils.draw_polygon(ax, sym.apply(sym.translation(0.6 * k, 0.0), FLAG - np.array([0.25, 0.47])),
                                facecolor=plot_utils.PALETTE[0])
    ax.text(0.0, -0.75, "… 左右に無限に続く …", ha="center", va="center", fontsize=10)
    plot_utils.setup_plane(ax, (-2.2, 2.2), (-1.0, 1.0), "並進対称（平行移動）")
    return fig


def create_snowflake_figure() -> Figure:
    """雪の結晶と、その元になる枝の半分を並べた図を作る."""
    fig, axes = plt.subplots(1, 2, figsize=(7.0, 3.4))
    ax = axes[0]
    for line in HALF_BRANCH:
        ax.plot(line[:, 0], line[:, 1], color=plot_utils.PALETTE[0], linewidth=2.0, solid_capstyle="round")
    ax.plot([0.0, 1.0], [0.0, 0.0], color=plot_utils.MIRROR_COLOR, linewidth=0.8, linestyle=":")
    plot_utils.setup_plane(ax, (-0.1, 1.1), (-0.55, 0.65), "枝の上半分")
    draw_snowflake(axes[1])
    axes[1].set_title("D6 の 12 個の変換を作用させた結果")
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を images に書き出す."""
    plot_utils.save_figure(create_symmetry_types_figure(), images / "ch01_symmetry_types.svg")
    plot_utils.save_figure(create_wagara_figure(), images / "ch01_wagara.svg")
    plot_utils.save_figure(create_snowflake_figure(), images / "ch01_snowflake.svg")


def main() -> None:
    """図を画面に表示する."""
    plot_utils.setup_font()
    create_symmetry_types_figure()
    create_wagara_figure()
    create_snowflake_figure()
    plt.show()


if __name__ == "__main__":
    main()
