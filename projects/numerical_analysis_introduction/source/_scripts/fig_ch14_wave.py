"""14 章: 波動方程式の陽解法の解のスナップショットと、粗い格子での分散の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from wave_1d import dalembert_fixed, gaussian, wave_solve  # examples/ch14_pde/wave_1d.py

import fig_common


def create_figure() -> Figure:
    """左: N = 200、nu = 0.9 のスナップショット。右: N = 50 で nu を変えた t = 1 の解."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.2, 3.4))
    xf = np.linspace(0.0, 1.0, 1001)

    n, nu = 200, 0.9
    x = np.linspace(0.0, 1.0, n + 1)
    dt = nu / n
    for k, t in enumerate((0.0, 0.15, 0.45)):
        nsteps = round(t / dt)
        u = gaussian(x) if nsteps == 0 else wave_solve(gaussian(x), nu, nsteps)[0]
        ax1.plot(xf, dalembert_fixed(gaussian, xf, nsteps * dt), color=fig_common.GRAY, linewidth=0.8)
        ax1.plot(x, u, color=fig_common.COLORS[k], linestyle="--", label=f"t = {nsteps * dt:.2f}")
    ax1.set_title(r"$N = 200$、$\nu = 0.9$（灰色の実線は厳密解）", fontsize=10)
    ax1.set_xlabel("x")
    ax1.set_ylabel("u")
    ax1.legend(fontsize=8)

    n = 50
    x = np.linspace(0.0, 1.0, n + 1)
    ax2.plot(xf, dalembert_fixed(gaussian, xf, 1.0), color=fig_common.GRAY, label="厳密解")
    for k, nu in enumerate((1.0, 0.5)):
        nsteps = round(1.0 / (nu / n))
        u, _ = wave_solve(gaussian(x), nu, nsteps)
        ax2.plot(x, u, "o-", markersize=2.5, linewidth=1.0, color=fig_common.COLORS[k + 1],
                 label=rf"$\nu = {nu}$")
    ax2.set_title(r"$N = 50$、$t = 1$", fontsize=10)
    ax2.set_xlabel("x")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
