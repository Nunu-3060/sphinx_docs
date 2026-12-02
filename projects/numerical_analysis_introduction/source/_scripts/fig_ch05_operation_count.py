"""5 章: LU 分解・前進後退代入・トーマス法の演算回数（両対数グラフ）."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from operation_count import lu_flops, substitution_flops, thomas_flops

import fig_common


def create_figure() -> Figure:
    """行列の大きさ n に対する演算回数を描き、傾き 3, 2, 1 の目安線を添える."""
    ns = np.unique(np.logspace(1, 4, 16).astype(int))
    fig, ax = plt.subplots()
    ax.loglog(ns, [lu_flops(int(n)) for n in ns], "o-", markersize=4, label="LU 分解（密行列）")
    ax.loglog(ns, [substitution_flops(int(n)) for n in ns], "s-", markersize=4, label="前進代入 + 後退代入")
    ax.loglog(ns, [thomas_flops(int(n)) for n in ns], "^-", markersize=4, label="トーマス法（三重対角）")
    fig_common.loglog_slope(ax, 30.0, 4e2, 3.0, length=10.0, label="傾き 3, 2, 1")
    fig_common.loglog_slope(ax, 30.0, 4e1, 2.0, length=10.0)
    fig_common.loglog_slope(ax, 30.0, 4e0, 1.0, length=10.0)
    ax.set_xlabel(r"行列の大きさ $n$")
    ax.set_ylabel("加減乗除の回数")
    ax.legend()
    return fig
