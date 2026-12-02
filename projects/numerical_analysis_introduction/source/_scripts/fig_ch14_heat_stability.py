"""14 章: 熱方程式の FTCS の安定（r = 0.4）と不安定（r = 0.55）の比較の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from heat_1d import heat_ftcs, hat_initial  # examples/ch14_pde/heat_1d.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """2 つの拡散数で解のスナップショットを描く."""
    n = 40
    dx = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    u0 = hat_initial(x)
    cases = [(0.4, [0, 20, 40, 80]), (0.55, [0, 20, 30, 34])]
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.2, 3.4), sharey=True)
    for ax, (r, steps) in zip(axes, cases):
        dt = r * dx**2
        for k, nstep in enumerate(steps):
            u = heat_ftcs(u0, r, nstep)
            ax.plot(x, u, "o-", markersize=2.5, linewidth=1.0, color=fig_common.COLORS[k],
                    label=f"{nstep} ステップ（t = {nstep * dt:.4f}）")
        ax.set_title(f"r = {r}" + ("（安定）" if r <= 0.5 else "（不安定）"))
        ax.set_xlabel("x")
        ax.set_ylim(-0.8, 1.8)
        ax.legend(loc="upper center", fontsize=7, ncol=2)
    axes[0].set_ylabel("u")
    fig.tight_layout()
    return fig
