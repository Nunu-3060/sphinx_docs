"""正方形のタイルの辺を曲線に置き換えて、エッシャー風のタイルを作る（第 12 章）.

2 つの規則を扱う。

* TTTT 型：向かい合う辺の組を、平行移動で移り合う同じ曲線に置き換える。
  できたタイルは平行移動だけで平面を埋める（対称変換群は p1）。
* C4C4C4C4 型（本書では「4 回回転型」と呼ぶ）：頂点 A で隣り合う 2 辺を、A のまわりの
  90° 回転で移り合う曲線に置き換える（頂点 C でも同様）。できたタイルは
  90° 回転と平行移動で平面を埋める（対称変換群は p4）。

どちらの規則でも、一方の辺を変形すると、それと組になった辺も同じように変形するので、
タイルどうしはすき間なく、重ならずにかみ合う。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from numpy.typing import NDArray

import plot_utils
from symmetry import apply, rotation

Points = NDArray[np.float64]

# 曲線を近似する点の数
SAMPLES = 60


def bump(t: NDArray[np.float64], coefficients: tuple[float, ...]) -> NDArray[np.float64]:
    """両端（t = 0, 1）で 0 になる曲線のずれ Σ c_k sin(kπt) を返す."""
    return sum((c * np.sin((k + 1) * math.pi * t) for k, c in enumerate(coefficients)),
               start=np.zeros_like(t))


def edge_curve(p: Points, q: Points, coefficients: tuple[float, ...], amount: float) -> Points:
    """点 p から点 q への線分を、左向きの法線の方向に amount × bump だけずらした曲線を返す."""
    t = np.linspace(0.0, 1.0, SAMPLES)
    e = q - p
    normal = np.array([-e[1], e[0]])
    offset = amount * bump(t, coefficients)
    return p + np.outer(t, e) + np.outer(offset, normal)


# 2 種類の辺の曲線の形（sin の係数）
CURVE_1 = (0.0, 0.22, 0.10)
CURVE_2 = (0.18, -0.12, 0.0, 0.05)

A = np.array([0.0, 0.0])
B = np.array([1.0, 0.0])
C = np.array([1.0, 1.0])
D = np.array([0.0, 1.0])


def tttt_tile(amount: float) -> tuple[Points, list[Points]]:
    """TTTT 型のタイルの輪郭と、組になる辺の曲線（色分け用）を返す."""
    ab = edge_curve(A, B, CURVE_1, amount)
    dc = ab + (D - A)                       # AB を上へ平行移動したものが DC
    ad = edge_curve(A, D, CURVE_2, amount)
    bc = ad + (B - A)                       # AD を右へ平行移動したものが BC
    outline = np.vstack([ab, bc[1:], dc[::-1][1:], ad[::-1][1:-1]])
    return outline, [ab, dc, ad, bc]


def c4_tile(amount: float) -> tuple[Points, list[Points]]:
    """4 回回転型のタイルの輪郭と、組になる辺の曲線を返す."""
    quarter = rotation(math.pi / 2.0)
    ab = edge_curve(A, B, CURVE_1, amount)
    ad = apply(quarter, ab)                                  # A のまわりに AB を 90° 回すと AD
    cd = edge_curve(C, D, CURVE_2, amount)
    cb = apply(rotation(math.pi / 2.0, (1.0, 1.0)), cd)      # C のまわりに CD を 90° 回すと CB
    outline = np.vstack([ab, cb[::-1][1:], cd[1:], ad[::-1][1:-1]])
    return outline, [ab, ad, cd, cb]


def tttt_tiling(outline: Points, n: int = 4) -> list[tuple[Points, int]]:
    """TTTT 型のタイルを正方格子で並べ、(輪郭, 色の番号) の一覧を返す."""
    return [(outline + [i, j], (i + 2 * j) % 3) for i in range(-n, n + 1) for j in range(-n, n + 1)]


def c4_tiling(outline: Points, n: int = 3) -> list[tuple[Points, int]]:
    """4 回回転型のタイルを、原点のまわりの 90° 回転 4 通りと、ベクトル (2, 0)、(0, 2) の平行移動で並べる."""
    tiles = []
    for k in range(4):
        rotated = apply(rotation(k * math.pi / 2.0), outline)
        for i in range(-n, n + 1):
            for j in range(-n, n + 1):
                tiles.append((rotated + [2.0 * i, 2.0 * j], k))
    return tiles


TILE_COLORS = [plot_utils.PALETTE[4], plot_utils.PALETTE[1], plot_utils.PALETTE[2], plot_utils.PALETTE[3]]
PAIR_COLORS = [plot_utils.PALETTE[5], plot_utils.PALETTE[5], plot_utils.PALETTE[0], plot_utils.PALETTE[0]]


def draw_tile_with_edges(ax: Axes, outline: Points, edges: list[Points], title: str) -> None:
    """1 枚のタイルと、組になる辺（同じ色）を描く."""
    plot_utils.draw_polygon(ax, outline, facecolor="0.92", edgecolor="none")
    for curve, color in zip(edges, PAIR_COLORS):
        ax.plot(curve[:, 0], curve[:, 1], color=color, linewidth=2.2)
    for p, label in zip((A, B, C, D), "ABCD"):
        xy = (float(p[0]), float(p[1]))
        ax.annotate(label, xy, ((xy[0] - 0.5) * 18, (xy[1] - 0.5) * 18), textcoords="offset points",
                    ha="center", va="center", fontsize=9)
    plot_utils.setup_plane(ax, (-0.45, 1.45), (-0.45, 1.45), title=title)


def draw_tiling(ax: Axes, tiles: list[tuple[Points, int]], lim: float = 2.4) -> None:
    """タイルの一覧を色分けして描く."""
    for outline, k in tiles:
        if np.abs(outline).min(axis=0).max() > lim + 1.5:
            continue
        plot_utils.draw_polygon(ax, outline, facecolor=TILE_COLORS[k % 4], linewidth=0.6)
    plot_utils.setup_plane(ax, (-lim, lim), (-lim * 0.75, lim * 0.75))


def create_figure(kind: str) -> Figure:
    """kind が 'tttt' なら TTTT 型、'c4' なら 4 回回転型のタイルとタイリングの図を作る."""
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.2), gridspec_kw={"width_ratios": [1.0, 1.8]})
    if kind == "tttt":
        outline, edges = tttt_tile(1.0)
        draw_tile_with_edges(axes[0], outline, edges, "TTTT 型のタイル")
        draw_tiling(axes[1], tttt_tiling(outline))
    else:
        outline, edges = c4_tile(1.0)
        draw_tile_with_edges(axes[0], outline, edges, "4 回回転型のタイル")
        draw_tiling(axes[1], c4_tiling(outline))
    return fig


def save_morph_video(path: Path) -> None:
    """正方形のタイルが TTTT 型、次に 4 回回転型のタイルへ変形していく動画を保存する."""
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=120)
    fig.subplots_adjust(0, 0, 1, 1)
    fps = 24
    morph, hold = 4 * fps, fps  # 変形に 4 秒、変形後に 1 秒止める
    segment = morph + hold

    def update(i: int) -> None:
        ax.clear()
        kind = "tttt" if i < segment else "c4"
        j = i % segment
        s = min(j / morph, 1.0)
        amount = 0.5 - 0.5 * math.cos(math.pi * s)  # 始めと終わりをゆっくり変化させる
        if kind == "tttt":
            draw_tiling(ax, tttt_tiling(tttt_tile(amount)[0]), lim=2.6)
            label = "TTTT 型（平行移動）"
        else:
            draw_tiling(ax, c4_tiling(c4_tile(amount)[0]), lim=2.6)
            label = "4 回回転型（90° 回転と平行移動）"
        ax.text(0.02, 0.96, label, transform=ax.transAxes, fontsize=11, va="top",
                bbox={"boxstyle": "round", "fc": "white", "alpha": 0.85})

    plot_utils.save_video(fig, update, 2 * segment, path, fps=fps)


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図と動画を作る."""
    plot_utils.save_figure(create_figure("tttt"), images / "ch12_escher_tttt.png", dpi=130)
    plot_utils.save_figure(create_figure("c4"), images / "ch12_escher_c4.png", dpi=130)
    if plot_utils.videos_enabled():
        save_morph_video(videos / "ch12_escher_morph.mp4")


def main() -> None:
    """2 種類のタイルとタイリングを表示する."""
    plot_utils.setup_font()
    create_figure("tttt")
    create_figure("c4")
    plt.show()


if __name__ == "__main__":
    main()
