"""12 章: オイラー法の局所打ち切り誤差と大域誤差の次数の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from ode_euler import global_error, local_error

import fig_common


def create_figure() -> Figure:
    """刻み幅 h に対する局所誤差と大域誤差を両対数グラフに描く."""
    fig, ax = plt.subplots()
    ns = np.array([10, 20, 40, 80, 160, 320, 640, 1280])
    hs = 2.0 / ns
    ax.loglog(hs, [local_error(float(h)) for h in hs], "o-", label="局所打ち切り誤差（1 ステップ）")
    ax.loglog(hs, [global_error(int(n)) for n in ns], "s-", label="大域誤差（t = 2）")
    fig_common.loglog_slope(ax, 2e-3, 3e-7, 2.0, length=20.0)
    fig_common.loglog_slope(ax, 2e-3, 3e-4, 1.0, length=20.0)
    ax.text(4.5e-2, 6e-3, "傾き 1", color=fig_common.GRAY, va="center")
    ax.text(4.5e-2, 1.2e-4, "傾き 2", color=fig_common.GRAY, va="center")
    ax.set_xlabel("刻み幅 $h$")
    ax.set_ylabel("誤差")
    ax.legend(loc="upper left")
    return fig
