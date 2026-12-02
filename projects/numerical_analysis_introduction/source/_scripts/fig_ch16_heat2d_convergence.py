"""16 章: 2 次元熱伝導の格子の細分化による収束試験の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from heat_2d import mode_error
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """厳密解との最大誤差を格子幅に対して両対数で描く."""
    ns = [7, 15, 31, 63, 127]
    h = 1.0 / (np.array(ns) + 1.0)
    fig, ax = plt.subplots()
    for method, label, marker in [("ftcs", r"FTCS（$\Delta t = h^2/4$）", "o"),
                                  ("be", r"後退オイラー法（$\Delta t = h/4$）", "s"),
                                  ("cn", r"クランク・ニコルソン法（$\Delta t = h/4$）", "^")]:
        ax.loglog(h, [mode_error(n, method) for n in ns], marker + "-", label=label)
    fig_common.loglog_slope(ax, 1e-2, 1.2e-3, 1.0, length=10.0, label="傾き 1")
    fig_common.loglog_slope(ax, 1e-2, 5e-6, 2.0, length=10.0, label="傾き 2")
    ax.set_xlabel("格子幅 $h$")
    ax.set_ylabel(r"最大誤差（$t = 0.05$）")
    ax.set_title(r"厳密解 $\sin(\pi x)\sin(\pi y)\,e^{-2\pi^2 t}$ との比較")
    ax.legend(fontsize=8)
    return fig
