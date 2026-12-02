"""15 章: ランダムウォークの軌跡と平均二乗変位の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from mc_random_walk import mean_square_displacement, random_walk

import fig_common


def create_figure() -> Figure:
    """左: 2 次元のランダムウォークの軌跡、右: 平均二乗変位と 4Dt."""
    rng = np.random.default_rng(1506)
    dt, sigma = 0.01, 0.1
    D = sigma**2 / (2.0 * dt)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT))

    few = random_walk(5, 1000, 2, sigma, rng)
    for k in range(5):
        ax1.plot(few[:, k, 0], few[:, k, 1], linewidth=0.7)
    ax1.plot(0.0, 0.0, "k*", markersize=10, label="出発点")
    ax1.set_aspect("equal", adjustable="datalim")
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$y$")
    ax1.set_title("軌跡の例（5 個、1000 ステップ）")
    ax1.legend(loc="lower right")

    path = random_walk(4000, 1000, 2, sigma, rng)
    msd = mean_square_displacement(path)
    t = dt * np.arange(path.shape[0])
    ax2.loglog(t[1:], msd[1:], label="平均二乗変位（4000 個の平均）")
    ax2.loglog(t[1:], 4.0 * D * t[1:], "--", color=fig_common.GRAY, label=r"$4Dt$（$D = \sigma^2 / (2\Delta t)$）")
    ax2.set_xlabel("時刻 $t$")
    ax2.set_ylabel(r"$\langle |\mathbf{x}(t)|^2 \rangle$")
    ax2.set_title("平均二乗変位は $t$ に比例する")
    ax2.legend()
    fig.tight_layout()
    return fig
