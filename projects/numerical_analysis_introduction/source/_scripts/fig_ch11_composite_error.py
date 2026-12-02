"""11 章: 複合台形則・中点則・シンプソン則の誤差の次数（両対数グラフ）."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from newton_cotes import midpoint, simpson, trapezoid

import fig_common


def create_figure() -> Figure:
    """∫_0^1 e^x dx の誤差を小区間の数 n に対して描く."""
    exact = math.e - 1.0
    ns = 2 ** np.arange(1, 15)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.2))
    for name, rule, marker in (("台形則", trapezoid, "o"), ("中点則", midpoint, "s"), ("シンプソン則", simpson, "^")):
        err = [abs(rule(np.exp, 0.0, 1.0, int(n)) - exact) for n in ns]
        ax.loglog(ns, np.maximum(err, 1e-17), marker=marker, markersize=4, label=name)
    fig_common.loglog_slope(ax, 8.0, 2e-4, -2.0, length=30.0)
    fig_common.loglog_slope(ax, 8.0, 1e-7, -4.0, length=30.0)
    ax.text(300.0, 1e-7, "傾き −2", fontsize=9)
    ax.text(300.0, 1e-14, "傾き −4", fontsize=9)
    ax.axhline(float(np.finfo(np.float64).eps), color=fig_common.GRAY, linewidth=0.8, linestyle=":")
    ax.set_xlabel(r"小区間の数 $n$（$h = 1/n$）")
    ax.set_ylabel("絶対誤差")
    ax.set_ylim(1e-17, 1)
    ax.legend(loc="upper right")
    return fig
