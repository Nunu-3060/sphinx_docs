"""8 章: ラグランジュの基底多項式の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from lagrange import lagrange_basis


def create_figure() -> Figure:
    """等間隔の 5 点のラグランジュ基底 ell_0, ..., ell_4 を描く."""
    xn = np.linspace(0.0, 1.0, 5)
    x = np.linspace(0.0, 1.0, 400)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 3.6))
    for k in range(len(xn)):
        color = fig_common.COLORS[k]
        ax.plot(x, lagrange_basis(xn, k, x), color=color, label=rf"$\ell_{k}(x)$")
        ax.plot(xn[k], 1.0, "o", color=color, markersize=6)
    ax.plot(xn, np.zeros_like(xn), "o", color="black", markersize=4, fillstyle="none")
    ax.axhline(0.0, color=fig_common.GRAY, linewidth=0.8)
    ax.set_xticks(xn, [f"$x_{k}$" for k in range(len(xn))])
    ax.set_ylabel(r"$\ell_k(x)$")
    ax.legend(ncol=5, loc="upper center", bbox_to_anchor=(0.5, 1.15))
    return fig
