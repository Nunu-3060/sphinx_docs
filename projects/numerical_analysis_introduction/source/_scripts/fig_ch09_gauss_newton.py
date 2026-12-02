"""9 章: ガウス・ニュートン法による非線形最小二乗法の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from gauss_newton_fit import gauss_newton, make_data, model, residual_and_jacobian


def create_figure() -> Figure:
    """左: データと当てはめたモデル、右: 反復ごとの更新量のノルム（片対数）."""
    t, y = make_data()
    r, J = residual_and_jacobian(t, y)
    p0 = np.array([1.0, 0.5, 0.0])
    p, history = gauss_newton(r, J, p0)
    tt = np.linspace(0.0, 4.0, 300)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, 3.6))
    ax1.plot(t, y, "o", color="black", markersize=4, label="データ")
    ax1.plot(tt, model(tt, p0[0], p0[1], p0[2]), color=fig_common.GRAY, linestyle=":", label="初期値のモデル")
    ax1.plot(tt, model(tt, p[0], p[1], p[2]), color=fig_common.BLUE, label="当てはめたモデル")
    ax1.set_xlabel("$t$")
    ax1.set_ylabel("$y$")
    ax1.legend(fontsize=8)
    k = np.arange(len(history))
    ax2.semilogy(k, [h[1] for h in history], "o-", markersize=3, label=r"更新量 $\|\mathbf{d}_k\|$")
    ax2.set_xlabel("反復回数 $k$")
    ax2.set_ylabel("ノルム")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
