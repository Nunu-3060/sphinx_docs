"""14 章: 2 次元のポアソン方程式の数値解と、誤差の収束の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from poisson_2d import f_exact, solve_poisson, u_exact  # examples/ch14_pde/poisson_2d.py

import fig_common

FORMAT = "png"


def create_figure() -> Figure:
    """左に N = 64 の数値解、右に格子幅と最大誤差の両対数グラフを描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.25, 3.6))
    xx, yy, u = solve_poisson(f_exact, 64)
    pcm = ax1.pcolormesh(xx, yy, u, shading="auto", cmap="viridis")
    ax1.contour(xx, yy, u, levels=8, colors="white", linewidths=0.6)
    fig.colorbar(pcm, ax=ax1, shrink=0.85)
    ax1.set_aspect("equal")
    ax1.set_xlabel("x")
    ax1.set_ylabel("y")
    ax1.set_title(r"数値解（$N = 64$）", fontsize=10)
    ax1.grid(False)

    ns = np.array([8, 16, 32, 64, 128])
    errs = []
    for n in ns:
        xx, yy, u = solve_poisson(f_exact, int(n))
        errs.append(np.max(np.abs(u - u_exact(xx, yy))))
    h = 1.0 / ns
    ax2.loglog(h, errs, "o-", label="5 点差分")
    fig_common.loglog_slope(ax2, h[-1], errs[-1] * 0.4, 2.0, length=8.0, label="傾き 2")
    ax2.set_xlabel(r"格子幅 $h$")
    ax2.set_ylabel("最大誤差")
    ax2.set_title("誤差の収束", fontsize=10)
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
