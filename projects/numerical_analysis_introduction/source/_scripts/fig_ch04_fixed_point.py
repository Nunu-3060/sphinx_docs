"""4 章: 不動点反復のくもの巣図（収束する例と発散する例）."""

from __future__ import annotations

import math
from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from fixed_point import fixed_point
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import fig_common


def cobweb(ax: Axes, g: Callable[[float], float], x0: float, steps: int, xlim: tuple[float, float]) -> None:
    """y = g(x) と y = x のグラフに、不動点反復の軌跡（くもの巣図）を描く.

    Args:
        ax: 描画先の Axes。
        g: 反復関数。
        x0: 初期値。
        steps: 描く反復の回数。
        xlim: 描く範囲（縦軸も同じ範囲にする）。
    """
    _, history = fixed_point(g, x0, max_iter=steps)
    x = np.linspace(xlim[0], xlim[1], 300)
    ax.plot(x, [g(t) for t in x], color=fig_common.BLUE, label=r"$y = g(x)$")
    ax.plot(x, x, color=fig_common.GRAY, linewidth=1.0, label=r"$y = x$")
    # (x_0, 下端) -> (x_0, x_1) -> (x_1, x_1) -> (x_1, x_2) -> ... と折れ線で結ぶ
    px = [history[0]]
    py = [xlim[0]]
    for k in range(len(history) - 1):
        px += [history[k], history[k + 1]]
        py += [history[k + 1], history[k + 1]]
    ax.plot(px, py, color=fig_common.ORANGE, linewidth=1.2, label="反復の軌跡")
    ax.plot([history[0]], [xlim[0]], "o", color=fig_common.ORANGE)
    ax.set_xlim(xlim)
    ax.set_ylim(xlim)
    ax.set_aspect("equal")
    ax.set_xlabel(r"$x$")
    ax.legend(loc="upper left", fontsize=8)


def create_figure() -> Figure:
    """g(x) = cos x（収束）と g(x) = x + x^2 - 2（発散）のくもの巣図を描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH, 3.6))
    cobweb(ax1, math.cos, 0.1, 12, (0.0, 1.2))
    ax1.set_title(r"$g(x) = \cos x$, $x_0 = 0.1$（収束）", fontsize=10)
    cobweb(ax2, lambda x: x + (x * x - 2.0), 1.45, 3, (1.0, 2.4))
    ax2.set_title(r"$g(x) = x + x^2 - 2$, $x_0 = 1.45$（発散）", fontsize=10)
    fig.tight_layout()
    return fig
