"""4 章: ニュートン法が振動する例と発散する例の図."""

from __future__ import annotations

import math
from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from newton_failures import newton_iterates

import fig_common


def draw_path(
    ax: Axes,
    f: Callable[[float], float],
    df: Callable[[float], float],
    x0: float,
    steps: int,
    xlim: tuple[float, float],
    labels: int,
) -> None:
    """関数のグラフと、ニュートン法の反復の経路（接線に沿った折れ線）を描く.

    Args:
        ax: 描画先の Axes。
        f: 関数。
        df: 導関数。
        x0: 初期値。
        steps: 描く反復の回数。
        xlim: 横軸の範囲。
        labels: 名前（x_0, x_1, ...）を書き込む近似値の個数。
    """
    xs = newton_iterates(f, df, x0, steps)
    t = np.linspace(xlim[0], xlim[1], 400)
    ax.plot(t, [f(v) for v in t], color=fig_common.BLUE)
    ax.axhline(0.0, color="black", linewidth=0.8)
    for k in range(len(xs) - 1):
        # (x_k, 0) -> (x_k, f(x_k)) -> (x_{k+1}, 0)
        ax.plot([xs[k], xs[k]], [0.0, f(xs[k])], color=fig_common.GRAY, linestyle=":", linewidth=1.0)
        ax.plot([xs[k], xs[k + 1]], [f(xs[k]), 0.0], color=fig_common.ORANGE, linewidth=1.2)
    ax.plot(xs, [0.0] * len(xs), "o", color=fig_common.ORANGE, markersize=4)
    for k, v in enumerate(xs[:labels]):
        if xlim[0] <= v <= xlim[1]:
            ax.annotate(f"$x_{k}$", (v, 0.0), textcoords="offset points", xytext=(4, 5 if k % 2 else -14))
    ax.set_xlim(xlim)
    ax.set_xlabel(r"$x$")


def create_figure() -> Figure:
    """x^3 - 2x + 2（x0 = 0 で振動）と arctan x（x0 = 1.5 で発散）を並べて描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH, 3.4))
    draw_path(ax1, lambda x: x**3 - 2.0 * x + 2.0, lambda x: 3.0 * x**2 - 2.0, 0.0, 4, (-2.0, 1.8), 2)
    ax1.set_title(r"$x^3 - 2x + 2$, $x_0 = 0$（振動）", fontsize=10)
    draw_path(ax2, math.atan, lambda x: 1.0 / (1.0 + x * x), 1.5, 3, (-6.0, 6.0), 4)
    ax2.set_title(r"$\arctan x$, $x_0 = 1.5$（発散）", fontsize=10)
    fig.tight_layout()
    return fig
