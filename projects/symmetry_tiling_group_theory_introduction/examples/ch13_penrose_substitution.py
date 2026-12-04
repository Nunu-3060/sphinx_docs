"""置換（インフレーション）を繰り返してペンローズタイリングを作る（第 13 章）.

ロビンソンの三角形（菱形を対角線で半分にした三角形）の分割を繰り返す。
各段階の太い三角形と細い三角形の枚数を数え、その比が黄金比 φ に近づくことを確かめる。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.collections import LineCollection, PolyCollection

import plot_utils
from penrose import PHI, Triangle, generations, subdivide, triangle_points

THIN_COLOR = plot_utils.PALETTE[1]
THICK_COLOR = plot_utils.PALETTE[4]


def draw_triangles(ax: Axes, triangles: list[Triangle], linewidth: float = 0.5) -> None:
    """三角形を種類ごとに塗り、菱形の輪郭（辺 CA と AB）だけを描く.

    辺 BC は、同じ菱形を作るもう 1 枚の三角形と共有する対角線なので描かない。
    """
    polys = [triangle_points(t) for t in triangles]
    colors = [THICK_COLOR if t[0] == 1 else THIN_COLOR for t in triangles]
    ax.add_collection(PolyCollection(polys, facecolors=colors, edgecolors="none"))
    segments = [[p[2], p[0], p[1]] for p in polys]
    ax.add_collection(LineCollection(segments, colors="0.15", linewidths=linewidth))


def create_tiles_figure() -> Figure:
    """ペンローズのタイル（カイトとダート、太い菱形と細い菱形）を角度とともに描く."""
    fig, axes = plt.subplots(1, 4, figsize=(10.0, 2.6))
    c36, s36 = math.cos(math.radians(36.0)), math.sin(math.radians(36.0))
    kite = np.array([[0.0, 0.0], [PHI * c36, -PHI * s36], [PHI, 0.0], [PHI * c36, PHI * s36]])
    dart = np.array([[0.0, 0.0], [PHI * c36, -PHI * s36], [1.0, 0.0], [PHI * c36, PHI * s36]])
    c72, s72 = math.cos(math.radians(72.0)), math.sin(math.radians(72.0))
    thick = np.array([[0.0, 0.0], [1.0, 0.0], [1.0 + c72, s72], [c72, s72]])
    thin = np.array([[0.0, 0.0], [1.0, 0.0], [1.0 + c36, s36], [c36, s36]])
    shapes = [(kite, "カイト", ["72°", "72°", "144°", "72°"], THICK_COLOR),
              (dart, "ダート", ["72°", "36°", "216°", "36°"], THIN_COLOR),
              (thick, "太い菱形", ["72°", "108°", "72°", "108°"], THICK_COLOR),
              (thin, "細い菱形", ["36°", "144°", "36°", "144°"], THIN_COLOR)]
    for ax, (shape, title, angles, color) in zip(axes, shapes):
        plot_utils.draw_polygon(ax, shape, facecolor=color, linewidth=1.0)
        center = shape.mean(axis=0)
        for p, label in zip(shape, angles):
            dist = float(np.linalg.norm(center - p))
            q = p + min(0.3, 0.45 * dist) * (center - p) / dist
            ax.text(q[0], q[1], label, ha="center", va="center", fontsize=8)
        lo, hi = shape.min(axis=0) - 0.2, shape.max(axis=0) + 0.2
        size = max(hi - lo)
        mid = (lo + hi) / 2.0
        plot_utils.setup_plane(ax, (mid[0] - size / 2, mid[0] + size / 2), (mid[1] - size / 2, mid[1] + size / 2),
                               title=title)
    return fig


def create_rule_figure() -> Figure:
    """ロビンソンの三角形の分割規則を示す図を作る."""
    fig, axes = plt.subplots(1, 4, figsize=(9.0, 2.6), gridspec_kw={"width_ratios": [1.0, 1.0, 1.4, 1.4]})
    thin: Triangle = (0, 0j, complex(math.cos(math.radians(-18)), math.sin(math.radians(-18))),
                      complex(math.cos(math.radians(18)), math.sin(math.radians(18))))
    b = complex(PHI * math.cos(math.radians(-54)), PHI * math.sin(math.radians(-54)))
    c = complex(PHI * math.cos(math.radians(54)), PHI * math.sin(math.radians(54)))
    thick: Triangle = (1, 0j, b, c)
    for ax, triangles, title in ((axes[0], [thin], "細い三角形"), (axes[1], subdivide([thin]), "分割後"),
                                 (axes[2], [thick], "太い三角形"), (axes[3], subdivide([thick]), "分割後")):
        polys = [triangle_points(t) for t in triangles]
        colors = [THICK_COLOR if t[0] == 1 else THIN_COLOR for t in triangles]
        ax.add_collection(PolyCollection(polys, facecolors=colors, edgecolors="0.15", linewidths=1.0))
        pts = np.vstack(polys)
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        mid, size = (lo + hi) / 2.0, max(hi - lo) * 1.15
        plot_utils.setup_plane(ax, (mid[0] - size / 2, mid[0] + size / 2), (mid[1] - size / 2, mid[1] + size / 2),
                               title=title)
    return fig


def create_generations_figure() -> Figure:
    """分割を 1 回から 5 回まで繰り返した様子を並べた図を作る."""
    gens = generations(5)
    fig, axes = plt.subplots(1, 5, figsize=(11.0, 2.5))
    for k, ax in enumerate(axes, start=1):
        draw_triangles(ax, gens[k], linewidth=0.5 if k < 4 else 0.3)
        plot_utils.setup_plane(ax, (-1.0, 1.0), (-1.0, 1.0), title=f"{k} 回")
    return fig


def save_growth_video(path: Path) -> None:
    """分割を 0 回から 7 回まで繰り返す様子の動画を保存する. 拡大して、細かくなる様子を見せる."""
    gens = generations(7)
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=120)
    fig.subplots_adjust(0, 0, 1, 1)
    fps = 24
    per = int(1.5 * fps)  # 1 段階を 1.5 秒

    def update(i: int) -> None:
        ax.clear()
        k = min(i // per, len(gens) - 1)
        draw_triangles(ax, gens[k], linewidth=max(0.2, 1.2 / (1.0 + k)))
        # 段階が進むにつれて中心付近を少しずつ拡大する
        zoom = 1.0 * (0.82 ** (i / per))
        plot_utils.setup_plane(ax, (-1.78 * zoom, 1.78 * zoom), (-zoom, zoom))
        ax.text(0.02, 0.96, f"分割 {k} 回（三角形 {len(gens[k])} 枚）", transform=ax.transAxes, fontsize=11,
                va="top", bbox={"boxstyle": "round", "fc": "white", "alpha": 0.85})

    plot_utils.save_video(fig, update, per * len(gens), path, fps=fps)


def counts(n: int) -> list[tuple[int, int]]:
    """分割 0 回から n 回までの、(細い三角形の数, 太い三角形の数) の一覧を返す."""
    return [(sum(1 for t in g if t[0] == 0), sum(1 for t in g if t[0] == 1)) for g in generations(n)]


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図と動画を作る."""
    plot_utils.save_figure(create_tiles_figure(), images / "ch13_penrose_tiles.svg")
    plot_utils.save_figure(create_rule_figure(), images / "ch13_robinson_rule.svg")
    plot_utils.save_figure(create_generations_figure(), images / "ch13_penrose_generations.png", dpi=160)
    if plot_utils.videos_enabled():
        save_growth_video(videos / "ch13_penrose_growth.mp4")


def main() -> None:
    """各段階の三角形の数と、太い三角形と細い三角形の比を表示する."""
    print(f"黄金比 φ = {PHI:.6f}")
    print("回数  細い  太い  太い/細い")
    for k, (thin, thick) in enumerate(counts(8)):
        ratio = f"{thick / thin:.6f}" if thin else "-"
        print(f"{k:4d} {thin:5d} {thick:5d}  {ratio}")
    plot_utils.setup_font()
    create_generations_figure()
    plt.show()


if __name__ == "__main__":
    main()
