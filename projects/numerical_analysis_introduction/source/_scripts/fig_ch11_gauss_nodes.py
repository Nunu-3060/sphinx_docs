"""11 章: ガウス・ルジャンドル公式の節点と重み."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from gauss_legendre import golub_welsch
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """n = 1, ..., 12 の節点を、重みに比例する大きさの点で描く."""
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.2))
    for n in range(1, 13):
        t, w = golub_welsch(n)
        ax.scatter(t, np.full(n, n), s=60.0 * w, color=fig_common.BLUE, zorder=3)
        ax.plot(np.linspace(-1.0, 1.0, n), np.full(n, n - 0.3), "|", color=fig_common.GRAY, markersize=5)
    ax.set_xlabel(r"節点 $x_i$（区間 $[-1, 1]$）")
    ax.set_ylabel(r"節点の数 $n$")
    ax.set_yticks(range(1, 13))
    ax.set_xlim(-1.08, 1.08)
    ax.invert_yaxis()
    ax.set_title("点の面積は重みに比例（灰色の縦線は等間隔の点）", fontsize=10)
    return fig
