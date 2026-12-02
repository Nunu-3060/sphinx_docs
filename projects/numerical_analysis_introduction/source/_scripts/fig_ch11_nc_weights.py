"""11 章: ニュートン・コーツ公式の重み（高次で負の重みが現れる）."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from newton_cotes import newton_cotes_weights

import fig_common


def create_figure() -> Figure:
    """m = 4, 8, 12 の重みと、重みの絶対値の和の増え方を描く."""
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 3.8))
    ax = axes[0]
    for m, color, marker in ((4, fig_common.BLUE, "o"), (8, fig_common.ORANGE, "s"), (12, fig_common.RED, "^")):
        x = np.linspace(0.0, 1.0, m + 1)
        ax.plot(x, newton_cotes_weights(m), marker=marker, color=color, markersize=5, linewidth=0.8,
                label=f"m = {m}")
    ax.axhline(0.0, color="black", linewidth=0.8)
    ax.set_xlabel(r"節点 $x_j$（区間 [0, 1]）")
    ax.set_ylabel(r"重み $w_j$")
    ax.set_title("重み")
    ax.legend()

    ax = axes[1]
    ms = np.arange(1, 17)
    total = [np.sum(np.abs(newton_cotes_weights(int(m)))) for m in ms]
    ax.semilogy(ms, total, "o-", markersize=4, color=fig_common.BLUE)
    ax.set_xlabel(r"公式の次数 $m$（節点は $m+1$ 個）")
    ax.set_ylabel(r"$\sum_j |w_j|$")
    ax.set_title("重みの絶対値の和")
    fig.tight_layout()
    return fig
