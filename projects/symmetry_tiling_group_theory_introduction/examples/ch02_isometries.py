"""第 2 章：平面の等長変換（平行移動・回転・鏡映・映進）とその合成.

実行すると、いくつかの変換の合成を行列で計算して種類を判定し、複素数による
表現と行列による表現が一致することを確かめる。最後に図を画面に表示する。
"""

import cmath
import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Arc, FancyArrowPatch
from numpy.typing import NDArray

import plot_utils
import symmetry as sym

# 左右対称でも回転対称でもない図形（F の字）。変換の結果が見分けやすい
LETTER_F = np.array([[0.0, 0.0], [0.3, 0.0], [0.3, 0.6], [0.8, 0.6], [0.8, 0.9], [0.3, 0.9],
                     [0.3, 1.2], [1.0, 1.2], [1.0, 1.5], [0.0, 1.5]]) * 0.6

ORIGINAL_COLOR = "0.80"


def draw_original(ax: Axes, points: NDArray[np.float64]) -> None:
    """変換する前の図形を薄い灰色で描く."""
    plot_utils.draw_polygon(ax, points, facecolor=ORIGINAL_COLOR, edgecolor="0.5")


def draw_arrow(ax: Axes, p: tuple[float, float], q: tuple[float, float], color: str = "black") -> None:
    """点 p から点 q へ矢印を描く."""
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle="-|>", mutation_scale=12, color=color, linewidth=1.2,
                                 zorder=6))


def create_four_isometries_figure() -> Figure:
    """平行移動・回転・鏡映・映進の例を並べた図を作る."""
    fig, axes = plt.subplots(1, 4, figsize=(11.0, 3.2))
    f = LETTER_F

    ax = axes[0]
    m = sym.translation(1.2, 0.3)
    draw_original(ax, f)
    plot_utils.draw_polygon(ax, sym.apply(m, f), facecolor=plot_utils.PALETTE[0])
    draw_arrow(ax, (0.1, 0.1), (1.3, 0.4))
    plot_utils.setup_plane(ax, (-0.3, 2.0), (-0.4, 1.4), "平行移動")

    ax = axes[1]
    center = (-0.1, -0.1)
    m = sym.rotation(math.radians(100.0), center)
    draw_original(ax, f)
    plot_utils.draw_polygon(ax, sym.apply(m, f), facecolor=plot_utils.PALETTE[1])
    ax.plot(*center, "o", color="black", markersize=4, zorder=6)
    ax.add_patch(Arc(center, 1.0, 1.0, theta1=40.0, theta2=140.0, color="black", linewidth=1.0, zorder=6))
    ax.text(center[0] + 0.05, center[1] - 0.18, "中心", ha="center", fontsize=9)
    plot_utils.setup_plane(ax, (-1.5, 0.8), (-0.4, 1.4), "回転（100°）")

    ax = axes[2]
    angle = math.radians(60.0)
    m = sym.reflection(angle)
    g = f + np.array([0.35, -0.1])
    draw_original(ax, g)
    plot_utils.draw_polygon(ax, sym.apply(m, g), facecolor=plot_utils.PALETTE[2])
    plot_utils.draw_mirror(ax, (-0.25 / math.tan(angle), -0.25), (1.3 / math.tan(angle), 1.3))
    plot_utils.setup_plane(ax, (-1.0, 1.3), (-0.4, 1.4), "鏡映")

    ax = axes[3]
    m = sym.glide_reflection(0.0, 1.2)
    g = f + np.array([-0.6, 0.1])
    draw_original(ax, g)
    mirrored = sym.apply(sym.reflection(0.0), g)
    plot_utils.draw_polygon(ax, mirrored, facecolor="none", edgecolor="0.5", linewidth=0.8)
    plot_utils.draw_polygon(ax, sym.apply(m, g), facecolor=plot_utils.PALETTE[3])
    plot_utils.draw_mirror(ax, (-0.8, 0.0), (1.4, 0.0), glide=True)
    draw_arrow(ax, (-0.5, -1.0), (0.7, -1.0))
    plot_utils.setup_plane(ax, (-0.9, 1.4), (-1.2, 1.2), "映進")
    return fig


def create_two_reflections_figure() -> Figure:
    """2 回の鏡映の合成が、平行移動または回転になることを示す図を作る."""
    fig, axes = plt.subplots(1, 2, figsize=(10.0, 3.8))

    # 平行な 2 本の鏡映の軸（x = 0 と x = 1.2）：合成は 2 × 1.2 = 2.4 の平行移動
    ax = axes[0]
    f = LETTER_F + np.array([-0.9, -0.45])
    m1 = sym.reflection(math.pi / 2.0, (0.0, 0.0))
    m2 = sym.reflection(math.pi / 2.0, (1.2, 0.0))
    draw_original(ax, f)
    plot_utils.draw_polygon(ax, sym.apply(m1, f), facecolor=plot_utils.PALETTE[4], alpha=0.5)
    plot_utils.draw_polygon(ax, sym.apply(sym.compose(m2, m1), f), facecolor=plot_utils.PALETTE[0])
    plot_utils.draw_mirror(ax, (0.0, -0.8), (0.0, 0.6))
    plot_utils.draw_mirror(ax, (1.2, -0.8), (1.2, 0.6))
    ax.text(0.0, -0.95, "$m_1$", ha="center")
    ax.text(1.2, -0.95, "$m_2$", ha="center")
    draw_arrow(ax, (-0.9, 0.75), (1.5, 0.75))
    ax.text(0.3, 0.82, "2.4 の平行移動", ha="center", fontsize=9)
    plot_utils.setup_plane(ax, (-1.1, 2.3), (-1.1, 1.0), "平行な軸：平行移動")

    # 角度 30° で交わる 2 本の鏡映の軸：合成は 60° の回転
    ax = axes[1]
    f = LETTER_F * 0.8 + np.array([0.5, 0.05])
    m1 = sym.reflection(0.0)
    m2 = sym.reflection(math.radians(30.0))
    draw_original(ax, f)
    plot_utils.draw_polygon(ax, sym.apply(m1, f), facecolor=plot_utils.PALETTE[4], alpha=0.5)
    plot_utils.draw_polygon(ax, sym.apply(sym.compose(m2, m1), f), facecolor=plot_utils.PALETTE[0])
    plot_utils.draw_mirror(ax, (-0.3, 0.0), (1.6, 0.0))
    c, s = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
    plot_utils.draw_mirror(ax, (-0.3 * c, -0.3 * s), (1.6 * c, 1.6 * s))
    ax.text(1.65, -0.08, "$m_1$")
    ax.text(1.6 * c + 0.05, 1.6 * s, "$m_2$")
    ax.plot(0.0, 0.0, "o", color="black", markersize=4, zorder=6)
    ax.add_patch(Arc((0.0, 0.0), 0.5, 0.5, theta1=0.0, theta2=60.0, color="black", linewidth=1.0, zorder=6))
    ax.text(0.33, 0.12, "60°", fontsize=9)
    plot_utils.setup_plane(ax, (-0.9, 1.9), (-1.1, 1.3), "交わる軸：回転")
    return fig


def fold(points: NDArray[np.float64], m: sym.Matrix, t: float) -> NDArray[np.float64]:
    """鏡映 m で移る途中の図形を返す. t = 0 で元の図形、t = 1 で鏡映の像になる."""
    result: NDArray[np.float64] = (1.0 - t) * points + t * sym.apply(m, points)
    return result


def smooth(t: float) -> float:
    """0 から 1 へなめらかに変化する値を返す（動きの始めと終わりをゆっくりにする）."""
    t = min(max(t, 0.0), 1.0)
    return t * t * (3.0 - 2.0 * t)


def save_composition_video(path: Path) -> None:
    """2 回の鏡映の合成が回転と等しいことを示す動画を作る."""
    fps = 24
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=100)
    fig.subplots_adjust(0.0, 0.0, 1.0, 1.0)
    f = LETTER_F * 0.8 + np.array([0.5, 0.05])
    m1 = sym.reflection(0.0)
    m2 = sym.reflection(math.radians(30.0))
    f1 = sym.apply(m1, f)
    f2 = sym.apply(sym.compose(m2, m1), f)
    c, s = math.cos(math.radians(30.0)), math.sin(math.radians(30.0))
    # 各場面の長さ（秒）
    scenes = [("start", 1.5), ("fold1", 2.0), ("fold2", 2.0), ("hold", 1.5), ("rotate", 2.5), ("end", 2.0)]
    starts: list[float] = []
    total = 0.0
    for _, length in scenes:
        starts.append(total)
        total += length

    def update(i: int) -> None:
        now = i / fps
        k = max(j for j, start in enumerate(starts) if start <= now)
        name, length = scenes[k]
        t = smooth((now - starts[k]) / length)
        ax.clear()
        plot_utils.draw_mirror(ax, (-0.6, 0.0), (1.8, 0.0))
        plot_utils.draw_mirror(ax, (-0.6 * c, -0.6 * s), (1.8 * c, 1.8 * s))
        ax.text(1.85, -0.08, "$m_1$", fontsize=12)
        ax.text(1.8 * c + 0.05, 1.8 * s, "$m_2$", fontsize=12)
        ax.plot(0.0, 0.0, "o", color="black", markersize=4, zorder=6)
        draw_original(ax, f)
        caption = ""
        if name == "start":
            caption = "F を 2 本の鏡映の軸で順に折り返す（軸のなす角は 30°）"
        elif name == "fold1":
            plot_utils.draw_polygon(ax, fold(f, m1, t), facecolor=plot_utils.PALETTE[4])
            caption = "$m_1$ に関する鏡映"
        elif name == "fold2":
            plot_utils.draw_polygon(ax, f1, facecolor=plot_utils.PALETTE[4], alpha=0.4)
            plot_utils.draw_polygon(ax, fold(f1, m2, t), facecolor=plot_utils.PALETTE[0])
            caption = "続いて $m_2$ に関する鏡映"
        elif name == "hold":
            plot_utils.draw_polygon(ax, f1, facecolor=plot_utils.PALETTE[4], alpha=0.4)
            plot_utils.draw_polygon(ax, f2, facecolor=plot_utils.PALETTE[0])
            caption = "向きが元に戻った（F が裏返っていない）"
        else:
            angle = 60.0 * (t if name == "rotate" else 1.0)
            plot_utils.draw_polygon(ax, f2, facecolor=plot_utils.PALETTE[0], alpha=0.5)
            rotated = sym.apply(sym.rotation(math.radians(angle)), f)
            plot_utils.draw_polygon(ax, rotated, facecolor=plot_utils.PALETTE[1], alpha=0.8)
            ax.add_patch(Arc((0.0, 0.0), 0.6, 0.6, theta1=0.0, theta2=max(angle, 0.1), color="black",
                             linewidth=1.2, zorder=6))
            caption = f"元の F を中心のまわりに {angle:.0f}° 回転すると重なる"
        ax.text(0.65, 1.9, caption, ha="center", fontsize=11)
        plot_utils.setup_plane(ax, (-2.2, 3.49), (-1.1, 2.1))

    plot_utils.save_video(fig, update, int(total * fps), path, fps=fps)


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図と動画を書き出す."""
    plot_utils.save_figure(create_four_isometries_figure(), images / "ch02_four_isometries.svg")
    plot_utils.save_figure(create_two_reflections_figure(), images / "ch02_two_reflections.svg")
    if plot_utils.videos_enabled():
        save_composition_video(videos / "ch02_composition.mp4")


def complex_to_matrix(a: complex, b: complex, flip: bool) -> sym.Matrix:
    """複素数の変換 z ↦ a z + b（flip が True なら z ↦ a z̄ + b）を同次座標の行列に直す."""
    c, s = a.real, a.imag
    if flip:
        return np.array([[c, s, b.real], [s, -c, b.imag], [0.0, 0.0, 1.0]])
    return np.array([[c, -s, b.real], [s, c, b.imag], [0.0, 0.0, 1.0]])


def main() -> None:
    """変換の合成を計算して種類を判定し、図を表示する."""
    examples = {
        "平行な軸の鏡映を 2 回": sym.compose(sym.reflection(math.pi / 2.0, (0.8, 0.0)), sym.reflection(math.pi / 2.0)),
        "30° で交わる軸の鏡映を 2 回": sym.compose(sym.reflection(math.radians(30.0)), sym.reflection(0.0)),
        "平行移動の後に回転": sym.compose(sym.rotation(math.pi / 2.0), sym.translation(1.0, 0.0)),
        "鏡映の後に軸の向きの平行移動": sym.compose(sym.translation(1.0, 0.0), sym.reflection(0.0)),
        "映進を 2 回": sym.compose(sym.glide_reflection(0.0, 1.0), sym.glide_reflection(0.0, 1.0)),
        "中心の異なる 180° の回転を 2 回": sym.compose(sym.rotation(math.pi, (1.0, 0.0)), sym.rotation(math.pi)),
    }
    np.set_printoptions(precision=3, suppress=True)
    for name, m in examples.items():
        print(f"{name} → {sym.classify(m)}")
        print(np.round(m, 3) + 0.0)  # + 0.0 で -0.0 を 0.0 にする

    # 複素数による表現：z ↦ e^{iθ} z + b は回転、z ↦ e^{iθ} z̄ + b は鏡映か映進
    a = cmath.exp(1j * math.radians(60.0))
    b = complex(1.0, 0.5)
    z = complex(0.3, 0.7)
    for flip in (False, True):
        w = a * (z.conjugate() if flip else z) + b
        p = sym.apply(complex_to_matrix(a, b, flip), [z.real, z.imag])
        print(f"flip={flip}: 複素数 {w:.3f}、行列 ({p[0]:.3f}, {p[1]:.3f})")

    plot_utils.setup_font()
    create_four_isometries_figure()
    create_two_reflections_figure()
    plt.show()


if __name__ == "__main__":
    main()
