"""3 章: 誤差の次数を両対数グラフの傾きとして読み取る図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from order_estimation import central_diff, forward_diff  # examples/ch03_conditioning/order_estimation.py

import fig_common


def create_figure() -> Figure:
    """前進差分と中心差分の誤差を刻み幅に対して両対数で描く."""
    f, x, exact = math.exp, 1.0, math.e
    hs = np.geomspace(1e-13, 1e-1, 97)
    e_fwd = [max(abs(forward_diff(f, x, float(h)) - exact), 1e-17) for h in hs]
    e_cen = [max(abs(central_diff(f, x, float(h)) - exact), 1e-17) for h in hs]
    fig, ax = plt.subplots()
    ax.loglog(hs, e_fwd, "o", markersize=3, label="前進差分")
    ax.loglog(hs, e_cen, "s", markersize=3, label="中心差分")
    fig_common.loglog_slope(ax, 1e-4, 3e-6, 1.0, length=1000.0, label="傾き 1, 2 の目安線")
    fig_common.loglog_slope(ax, 1e-4, 1e-10, 2.0, length=1000.0)
    ax.annotate("打ち切り誤差が支配的", (1e-5, 1.0), fontsize=9)
    ax.annotate("丸め誤差が支配的", (2e-13, 1.0), fontsize=9)
    ax.set_ylim(1e-12, 10)
    ax.set_xlabel("刻み幅 h")
    ax.set_ylabel("誤差")
    ax.set_title(r"$f(x) = e^x$ の $x = 1$ での微分の誤差")
    ax.legend(loc="lower left")
    return fig
