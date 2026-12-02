"""12 章: 硬い問題での前進オイラー法の破綻と後退オイラー法の図."""

from __future__ import annotations

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from ode_euler import euler
from ode_stiff import Vector, backward_euler, exact_stiff, f_stiff, jac_stiff

import fig_common


def create_figure() -> Figure:
    """初期の急な変化（左）と誤差の時間変化（右）を描く."""
    y0 = np.array([0.0])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.0))
    tt = np.linspace(0.0, 0.03, 600)
    ax1.plot(tt, exact_stiff(tt), color=fig_common.GRAY, label="厳密解")
    t, Y = euler(f_stiff, 0.0, 0.03, y0, 16)  # h = 0.001875（z = -1.875 で振動しながら減衰）
    ax1.plot(t, Y[:, 0], "o-", color=fig_common.BLUE, markersize=3, label="前進オイラー法 h = 0.001875")
    t, Y = backward_euler(f_stiff, jac_stiff, 0.0, 0.03, y0, 15)
    ax1.plot(t, Y[:, 0], "s-", color=fig_common.GREEN, markersize=3, label="後退オイラー法 h = 0.002")
    ax1.set_xlabel("$t$")
    ax1.set_ylabel("$y$")
    ax1.set_title("初期の速い変化（0 ≤ t ≤ 0.03）", fontsize=10)
    ax1.legend(fontsize=8)
    cases: list[tuple[str, str, Callable[[], tuple[Vector, Vector]]]] = [
        ("前進オイラー法 h = 0.00205", fig_common.RED, lambda: euler(f_stiff, 0.0, 0.41, y0, 200)),
        ("前進オイラー法 h = 0.00195", fig_common.BLUE, lambda: euler(f_stiff, 0.0, 0.39, y0, 200)),
        ("後退オイラー法 h = 0.04", fig_common.GREEN,
         lambda: backward_euler(f_stiff, jac_stiff, 0.0, 0.4, y0, 10)),
    ]
    for label, color, run in cases:
        t, Y = run()
        err = np.abs(Y[:, 0] - exact_stiff(t))
        ax2.semilogy(t[1:], err[1:], color=color, label=label)
    ax2.set_xlabel("$t$")
    ax2.set_ylabel("誤差 $|y_n - y(t_n)|$")
    ax2.set_title("誤差の時間変化", fontsize=10)
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
