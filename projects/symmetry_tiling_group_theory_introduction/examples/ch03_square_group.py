"""第 3 章：正方形の 8 つの対称変換と、そのケーリー表（二面体群 D4）.

r を中心のまわりの 90° の回転、s を横の軸（x 軸）に関する鏡映とし、
8 つの元を e, r, r², r³, s, rs, r²s, r³s の順に並べる。ケーリー表の
i 行 j 列は「i 番目の元 ∘ j 番目の元」（j 番目の元を先に作用させる）である。

実行すると、各元の種類とケーリー表を表示し、図を画面に表示する。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from numpy.typing import NDArray

import plot_utils
import symmetry as sym

# 元の名前（表示用）と、図の中で使う数式の表記
NAMES = ["e", "r", "r^2", "r^3", "s", "rs", "r^2s", "r^3s"]
TEX_NAMES = ["$e$", "$r$", "$r^2$", "$r^3$", "$s$", "$rs$", "$r^2s$", "$r^3s$"]

# 正方形の頂点（反時計回りに 1, 2, 3, 4 の番号を付ける）
SQUARE = np.array([[1.0, 1.0], [-1.0, 1.0], [-1.0, -1.0], [1.0, -1.0]])
# 向きが分かるように、頂点 1 の近くに置く小さな三角形の印
MARK = np.array([[0.35, 0.95], [0.95, 0.95], [0.95, 0.35]])


def d4_elements() -> list[sym.Matrix]:
    """D4 の 8 つの元を e, r, r², r³, s, rs, r²s, r³s の順に返す."""
    r = sym.rotation(math.pi / 2.0)
    s = sym.reflection(0.0)
    rotations = [np.linalg.matrix_power(r, k) for k in range(4)]
    return rotations + [sym.compose(rk, s) for rk in rotations]


def draw_square(ax: Axes, m: sym.Matrix, title: str | None = None, face: str = plot_utils.PALETTE[4]) -> None:
    """変換 m で移した正方形を、頂点の番号と向きの印とともに描く."""
    square = sym.apply(m, SQUARE)
    plot_utils.draw_polygon(ax, square, facecolor=face, edgecolor="0.2")
    plot_utils.draw_polygon(ax, sym.apply(m, MARK), facecolor=plot_utils.PALETTE[5], edgecolor="none")
    for k, p in enumerate(square):
        ax.text(p[0] * 0.72, p[1] * 0.72, str(k + 1), ha="center", va="center", fontsize=11)
    plot_utils.setup_plane(ax, (-1.6, 1.6), (-1.6, 1.6), title)


def draw_axis_of(ax: Axes, m: sym.Matrix) -> None:
    """m が鏡映なら鏡映の軸を、回転なら中心の点を描く."""
    kind = sym.classify(m)
    if kind == "鏡映":
        # 鏡映の軸の向きは、行列の左上 2 行 2 列 [[cos 2θ, sin 2θ], [sin 2θ, -cos 2θ]] から求める
        theta = 0.5 * math.atan2(m[1, 0], m[0, 0])
        d = 1.5 * np.array([math.cos(theta), math.sin(theta)])
        plot_utils.draw_mirror(ax, -d, d)
    elif kind == "回転":
        ax.plot(0.0, 0.0, "o", color="black", markersize=4, zorder=6)


def create_symmetries_figure() -> Figure:
    """正方形の 8 つの対称変換の結果を並べた図を作る."""
    fig, axes = plt.subplots(2, 4, figsize=(9.0, 4.9))
    labels = ["恒等変換", "90° の回転", "180° の回転", "270° の回転",
              "鏡映（横の軸）", "鏡映（45° の軸）", "鏡映（縦の軸）", "鏡映（135° の軸）"]
    for ax, m, tex, label in zip(axes.ravel(), d4_elements(), TEX_NAMES, labels):
        draw_square(ax, m, f"{tex}：{label}")
        draw_axis_of(ax, m)
    return fig


def create_cayley_figure() -> Figure:
    """D4 のケーリー表を、元ごとに色分けした図を作る."""
    elements = d4_elements()
    table = sym.cayley_table(elements)
    colors = ["#FFFFFF", "#CFE3F3", "#9CC7E8", "#5FA4D9", "#F7DDB0", "#F1C27A", "#E9A443", "#D9822B"]
    fig, ax = plt.subplots(figsize=(5.0, 5.0))
    n = len(elements)
    for i in range(n):
        for j in range(n):
            k = table[i][j]
            ax.add_patch(Rectangle((j, n - 1 - i), 1.0, 1.0, facecolor=colors[k], edgecolor="0.4"))
            ax.text(j + 0.5, n - 0.5 - i, TEX_NAMES[k], ha="center", va="center", fontsize=12)
        ax.text(-0.5, n - 0.5 - i, TEX_NAMES[i], ha="center", va="center", fontsize=12, fontweight="bold")
        ax.text(i + 0.5, n + 0.5, TEX_NAMES[i], ha="center", va="center", fontsize=12, fontweight="bold")
    ax.text(-0.5, n + 0.5, "$\\circ$", ha="center", va="center", fontsize=14)
    ax.plot([0.0, 0.0], [0.0, n + 1.0], color="black", linewidth=1.2)
    ax.plot([-1.0, n], [n, n], color="black", linewidth=1.2)
    plot_utils.setup_plane(ax, (-1.05, n + 0.05), (-0.05, n + 1.05))
    return fig


def interpolate(m: sym.Matrix, t: float) -> NDArray[np.float64]:
    """恒等変換から m へ連続的に変化する途中の 2 行 2 列の行列を返す.

    回転は角度を少しずつ増やし、鏡映は点を鏡映の軸に向かって押しつぶしてから
    反対側へ広げる（鏡映は連続的な動きでは実現できないので、裏返す様子を表す）。
    """
    if sym.classify(m) == "回転":
        angle = math.atan2(m[1, 0], m[0, 0])
        if angle <= 0.0:
            angle += 2.0 * math.pi
        c, s = math.cos(angle * t), math.sin(angle * t)
        return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]])
    result: NDArray[np.float64] = (1.0 - t) * sym.identity() + t * m
    return result


def save_symmetries_video(path: Path) -> None:
    """正方形に 8 つの対称変換を順に施す動画を作る."""
    fps = 24
    move, hold = 1.4, 0.8
    fig, ax = plt.subplots(figsize=(4.8, 3.6), dpi=100)
    fig.subplots_adjust(0.0, 0.0, 1.0, 0.88)
    elements = d4_elements()
    segment = move + hold
    frames = int(len(elements) * segment * fps)

    def update(i: int) -> None:
        now = i / fps
        k = min(int(now // segment), len(elements) - 1)
        t = min((now - k * segment) / move, 1.0)
        t = t * t * (3.0 - 2.0 * t)
        m = elements[k]
        ax.clear()
        plot_utils.draw_polygon(ax, SQUARE, facecolor="none", edgecolor="0.6", linewidth=1.0)
        draw_square(ax, interpolate(m, t))
        draw_axis_of(ax, m)
        ax.set_xlim(-2.1, 2.1)
        ax.set_title(f"{TEX_NAMES[k]}（{k + 1} / 8）：{sym.classify(m)}", fontsize=13)

    plot_utils.save_video(fig, update, frames, path, fps=fps)


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図と動画を書き出す."""
    plot_utils.save_figure(create_symmetries_figure(), images / "ch03_square_symmetries.svg")
    plot_utils.save_figure(create_cayley_figure(), images / "ch03_cayley_table.svg")
    if plot_utils.videos_enabled():
        save_symmetries_video(videos / "ch03_square_symmetries.mp4")


def main() -> None:
    """各元の種類と位数、ケーリー表を表示し、図を画面に表示する."""
    elements = d4_elements()
    for name, m in zip(NAMES, elements):
        print(f"{name:5s}: {sym.classify(m)}（位数 {sym.order(m)}）")
    print("ケーリー表（i 行 j 列は、j 列の元を先に、i 行の元を後に作用させた合成）")
    print("      " + "".join(f"{name:6s}" for name in NAMES))
    for name, row in zip(NAMES, sym.cayley_table(elements)):
        print(f"{name:6s}" + "".join(f"{NAMES[k]:6s}" for k in row))
    plot_utils.setup_font()
    create_symmetries_figure()
    create_cayley_figure()
    plt.show()


if __name__ == "__main__":
    main()
