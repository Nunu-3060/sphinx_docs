"""9 章: チェビシェフ係数の減衰と近似誤差の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from chebyshev_approx import FUNCTIONS, chebyshev_approx, chebyshev_coefficients, max_error


def create_figure() -> Figure:
    """左: 係数 |c_k|（偶数番目）、右: 次数と最大誤差（両対数）."""
    x = np.linspace(-1.0, 1.0, 20001)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, 3.6))
    degrees = np.array([2, 4, 8, 16, 32, 64, 128, 256])
    k = np.arange(0, 81, 2)  # 偶数番目の係数
    for name, f in FUNCTIONS.items():
        coef = np.abs(chebyshev_coefficients(f, 80))
        ax1.semilogy(k, np.maximum(coef[k], 1e-17), "o-", markersize=2.5, linewidth=1.0, label=name)
        errs = [max_error(chebyshev_approx(f, int(d)), f, x) for d in degrees]
        ax2.loglog(degrees, errs, "o-", markersize=3, label=name)
    ax1.set_xlabel("$k$（偶数）")
    ax1.set_ylabel(r"$|c_k|$")
    ax1.set_ylim(1e-17, 10)
    ax1.legend(fontsize=8)
    fig_common.loglog_slope(ax2, 16, 2e-2, -1.0, length=8.0, label="傾き $-1$")
    ax2.set_xlabel("次数 $n$")
    ax2.set_ylabel("最大誤差")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
