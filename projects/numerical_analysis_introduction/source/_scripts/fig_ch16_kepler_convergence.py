"""16 章: ケプラー問題の収束試験の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from kepler import PERIOD, STEPPERS, period_error
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """1 周期後の位置の誤差を刻み幅に対して両対数で描く."""
    ns = [2**k for k in range(6, 15)]
    dts = PERIOD / np.array(ns, dtype=float)
    fig, ax = plt.subplots()
    for (name, step), marker in zip(STEPPERS.items(), ["o", "s", "^"]):
        ax.loglog(dts, [period_error(step, n) for n in ns], marker + "-", label=name)
    fig_common.loglog_slope(ax, 1.5e-3, 3e-2, 1.0, length=20.0, label="傾き 1")
    fig_common.loglog_slope(ax, 1.5e-3, 2e-6, 2.0, length=20.0, label="傾き 2")
    fig_common.loglog_slope(ax, 1.5e-3, 3e-13, 4.0, length=10.0, label="傾き 4")
    ax.set_xlabel(r"刻み幅 $\Delta t$")
    ax.set_ylabel("1 周期後の位置の誤差")
    ax.set_title("ケプラー問題の収束試験（離心率 0.6）")
    ax.legend(loc="lower right", fontsize=8)
    return fig
