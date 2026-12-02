"""4 章: 連続する誤差 e_k と e_{k+1} の関係（両対数グラフの傾きが収束次数）."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from root_convergence import error_histories

import fig_common

MARKERS = {"二分法": "o", "不動点反復": "s", "ニュートン法": "^", "割線法": "D"}


def create_figure() -> Figure:
    """各手法の点 (e_k, e_{k+1}) を両対数グラフに描き、傾き 1, 1.618, 2 の目安線を添える."""
    histories = error_histories()
    fig, ax = plt.subplots()
    for name, errors in histories.items():
        nz = [e for e in errors if e > 0.0]
        ax.loglog(nz[:-1], nz[1:], marker=MARKERS[name], markersize=4, linewidth=1.0, label=name)
    golden = (1.0 + math.sqrt(5.0)) / 2.0
    fig_common.loglog_slope(ax, 1e-14, 3e-16, 1.0, length=1e12, label="傾き 1")
    ax.plot([1e-8, 1e-1], [0.1 * 1e-8**golden, 0.1 * 1e-1**golden], color=fig_common.BROWN, linestyle="-.",
            linewidth=1.0, label=r"傾き $(1+\sqrt{5})/2 \approx 1.618$")
    ax.plot([1e-7, 1e-1], [0.02 * 1e-7**2, 0.02 * 1e-1**2], color="black", linestyle=":", linewidth=1.2,
            label="傾き 2")
    ax.set_xlabel(r"誤差 $e_k$")
    ax.set_ylabel(r"次の反復の誤差 $e_{k+1}$")
    ax.set_xlim(1e-16, 2.0)
    ax.set_ylim(1e-17, 2.0)
    ax.legend(loc="lower right", fontsize=8)
    return fig
