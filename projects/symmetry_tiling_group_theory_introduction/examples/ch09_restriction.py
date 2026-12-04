"""第 9 章 結晶学的制限定理（格子を保つ回転は 2・3・4・6 回に限る）を確かめる.

* report()：回転行列のトレース 2 cos(2π/n) が整数になる n を調べる。
* 図：最も近い 2 つの格子点 A、B を互いのまわりに回転させると、n = 5 や
  n >= 7 では A、B より近い格子点の組ができてしまうこと（矛盾）を示す。
"""

import math
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import plot_utils
from symmetry import apply, rotation
from tiling import Points


def report() -> None:
    """n = 1〜12 について、n 回回転の行列のトレース 2 cos(2π/n) と、それが整数かを表示する."""
    print(" n   2cos(2π/n)  整数か")
    for n in range(1, 13):
        trace = 2.0 * math.cos(2.0 * math.pi / n)
        is_integer = abs(trace - round(trace)) < 1e-9
        print(f"{n:2d}  {trace:+10.6f}  {'はい' if is_integer else 'いいえ'}")


def rotated_pair(n: int) -> tuple[Points, Points]:
    """A = (0, 0)、B = (1, 0) に対し、B を A のまわりに 2π/n、A を B のまわりに -2π/n 回転した点を返す."""
    theta = 2.0 * math.pi / n
    b_rot = apply(rotation(theta, (0.0, 0.0)), (1.0, 0.0))
    a_rot = apply(rotation(-theta, (1.0, 0.0)), (0.0, 0.0))
    return b_rot, a_rot


def create_figure() -> Figure:
    """n = 4、5、6、8 について、回転で得られる点 B'、A' の位置を描いた図を返す."""
    cases = [4, 5, 6, 8]
    fig, axes = plt.subplots(1, len(cases), figsize=(10.0, 3.0))
    for ax, n in zip(axes, cases):
        b_rot, a_rot = rotated_pair(n)
        distance = float(np.linalg.norm(b_rot - a_rot))
        ax.plot([0.0, 1.0], [0.0, 0.0], color="0.3", linewidth=1.5)
        ax.plot([0.0, b_rot[0]], [0.0, b_rot[1]], color=plot_utils.PALETTE[0], linestyle=":", linewidth=1.2)
        ax.plot([1.0, a_rot[0]], [0.0, a_rot[1]], color=plot_utils.PALETTE[1], linestyle=":", linewidth=1.2)
        ax.plot([a_rot[0], b_rot[0]], [a_rot[1], b_rot[1]], color=plot_utils.PALETTE[5], linewidth=2.0)
        for (x, y), label, color in [((0.0, 0.0), "A", "0.1"), ((1.0, 0.0), "B", "0.1"),
                                     (tuple(b_rot), "B'", plot_utils.PALETTE[0]),
                                     (tuple(a_rot), "A'", plot_utils.PALETTE[1])]:
            ax.scatter([x], [y], color=color, s=30, zorder=5)
            ax.text(x, y - 0.17, label, ha="center", va="top", fontsize=11, color=color)
        verdict = "矛盾" if 1e-9 < distance < 1.0 - 1e-9 else "矛盾しない"
        ax.set_title(f"$n = {n}$：$|A'B'| = {distance:.3f}$\n（{verdict}）", fontsize=10)
        plot_utils.setup_plane(ax, (-0.8, 1.8), (-0.45, 1.25))
    fig.tight_layout()
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を書き出す."""
    plot_utils.save_figure(create_figure(), images / "ch09_restriction.svg")


def main() -> None:
    """トレースの表を表示し、図を表示する."""
    plot_utils.setup_font()
    report()
    create_figure()
    plt.show()


if __name__ == "__main__":
    main()
