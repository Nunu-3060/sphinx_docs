"""14 章: 熱方程式の FTCS・後退オイラー法・クランク・ニコルソン法の誤差の収束の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from heat_1d import heat_errors  # examples/ch14_pde/heat_1d.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """格子幅 dx と t = 0.1 での最大誤差を両対数で描く."""
    ns = [10, 20, 40, 80, 160, 320]
    errs = np.array([heat_errors(n, 0.1) for n in ns])
    dx = 1.0 / np.array(ns, dtype=float)
    fig, ax = plt.subplots()
    ax.loglog(dx, errs[:, 0], "o-", label=r"FTCS（$r \approx 0.4$）")
    ax.loglog(dx, errs[:, 1], "s-", label=r"後退オイラー法（$\Delta t = \Delta x$）")
    ax.loglog(dx, errs[:, 2], "^-", label=r"クランク・ニコルソン法（$\Delta t = \Delta x$）")
    fig_common.loglog_slope(ax, 4e-3, 5e-3, 1.0, length=10.0, label="傾き 1")
    fig_common.loglog_slope(ax, 4e-3, 1.5e-6, 2.0, length=10.0)
    ax.text(1.2e-2, 1.5e-6 * 3.0**2 * 0.5, "傾き 2", fontsize=9, color=fig_common.GRAY)
    ax.set_xlabel(r"格子幅 $\Delta x$")
    ax.set_ylabel(r"最大誤差（$t = 0.1$）")
    ax.legend(fontsize=8)
    return fig
