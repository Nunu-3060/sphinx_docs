"""16 章: 製造解の方法による収束試験の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from vv_manufactured import convergence_table, solve_buggy, solve_conservative

import fig_common


def create_figure() -> Figure:
    """正しい実装と誤りを含む実装の誤差を格子幅に対して両対数で描く."""
    ns = [2**k - 1 for k in range(3, 11)]
    h = 1.0 / (np.array(ns) + 1.0)
    fig, ax = plt.subplots()
    ax.loglog(h, convergence_table(solve_conservative, ns), "o-", label="正しい実装（保存形の差分）")
    ax.loglog(h, convergence_table(solve_buggy, ns), "s-", label=r"誤りを含む実装（$k'u'$ の項が無い）")
    fig_common.loglog_slope(ax, 2e-3, 1.5e-7, 2.0, length=30.0, label="傾き 2")
    ax.set_xlabel("格子幅 $h$")
    ax.set_ylabel("製造解との最大誤差")
    ax.set_title(r"$-(k u')' = f$、製造解 $u = e^x \sin(\pi x)$")
    ax.legend()
    return fig
