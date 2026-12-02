"""8 章: 節点多項式の大きさと補間の最大誤差の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from lagrange import chebyshev_nodes
from runge_phenomenon import equispaced_nodes, max_errors, node_polynomial


def create_figure() -> Figure:
    """左: 12 次の節点多項式 |w(x)|、右: 次数と最大誤差（片対数）."""
    x = np.linspace(-1.0, 1.0, 4001)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, 3.6))
    n = 12
    ax1.semilogy(x, np.abs(node_polynomial(equispaced_nodes(n), x)) + 1e-30, color=fig_common.BLUE, label="等間隔")
    ax1.semilogy(x, np.abs(node_polynomial(chebyshev_nodes(n), x)) + 1e-30, color=fig_common.ORANGE,
                 label="チェビシェフ点")
    ax1.set_ylim(1e-8, 1e-1)
    ax1.set_xlabel("$x$")
    ax1.set_ylabel(r"$|w(x)|$")
    ax1.set_title(f"節点多項式（{n} 次）")
    ax1.legend(loc="lower center")

    degrees = list(range(2, 61, 2))
    err_eq, err_ch = max_errors(degrees, x)
    ax2.semilogy(degrees, err_eq, "o-", color=fig_common.BLUE, markersize=3, label="等間隔")
    ax2.semilogy(degrees, err_ch, "s-", color=fig_common.ORANGE, markersize=3, label="チェビシェフ点")
    ax2.set_xlabel("次数 $n$")
    ax2.set_ylabel("最大誤差")
    ax2.set_title("ルンゲ関数の補間の最大誤差")
    ax2.legend()
    fig.tight_layout()
    return fig
