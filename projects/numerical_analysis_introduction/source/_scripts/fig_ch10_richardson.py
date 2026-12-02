"""10 章: リチャードソン補外による中心差分の精度の向上."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from richardson import richardson_table

import fig_common


def create_figure() -> Figure:
    """補外の表の各列の誤差を刻み幅に対して描く."""
    f, x, exact = math.sin, 1.0, math.cos(1.0)
    h0, levels = 0.8, 9
    table = richardson_table(f, x, h0, levels)
    hs = h0 / 2.0 ** np.arange(levels)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.2))
    markers = ["o", "s", "^", "D", "v"]
    for j in range(5):
        err = np.abs(table[j:, j] - exact)
        ax.loglog(hs[j:], np.maximum(err, 1e-17), marker=markers[j], markersize=4,
                  label=f"列 j = {j}（$O(h^{{{2 * j + 2}}})$）")
    ax.axhline(float(np.finfo(np.float64).eps), color=fig_common.GRAY, linewidth=0.8, linestyle=":")
    ax.text(0.3, 3e-16, r"$\varepsilon_{\mathrm{mach}}$", fontsize=9)
    ax.set_xlabel(r"刻み幅 $h$（表の各行の中心差分の刻み幅）")
    ax.set_ylabel("絶対誤差")
    ax.set_ylim(1e-17, 1)
    ax.legend(loc="lower right", fontsize=8)
    return fig
