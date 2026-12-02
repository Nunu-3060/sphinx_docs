"""7 章: べき乗法・逆反復法・レイリー商反復の収束の比較の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from power_method import inverse_iteration, power_method, rayleigh_quotient_iteration, symmetric_test_matrix

import fig_common


def create_figure() -> Figure:
    """固有値 10, 9, 5, 3, 2, 1 の対称行列で、3 つの方法の固有値の誤差の推移を描く."""
    lam = np.array([10.0, 9.0, 5.0, 3.0, 2.0, 1.0])
    A = symmetric_test_matrix(lam)
    x0 = np.ones(len(lam))
    runs = [
        (r"べき乗法（$\lambda = 10$ に収束）", power_method(A, x0).history, 10.0, fig_common.GRAY, "o"),
        (r"逆反復法 $\sigma = 9.8$（$\lambda = 10$）", inverse_iteration(A, 9.8, x0).history, 10.0,
         fig_common.BLUE, "s"),
        (r"逆反復法 $\sigma = 4.6$（$\lambda = 5$）", inverse_iteration(A, 4.6, x0).history, 5.0,
         fig_common.GREEN, "^"),
        (r"レイリー商反復（$\lambda = 5$）", rayleigh_quotient_iteration(A, x0).history, 5.0, fig_common.RED, "D"),
    ]
    fig, ax = plt.subplots()
    for name, hist, target, color, marker in runs:
        err = np.maximum(np.abs(np.array(hist) - target), 1e-16)
        ax.semilogy(err, marker=marker, markersize=3, color=color, label=name)
    ax.set_xlim(-2, 60)
    ax.set_ylim(1e-16, 10)
    ax.set_xlabel("反復回数 k")
    ax.set_ylabel("固有値の誤差（1e-16 未満は 1e-16 として表示）")
    ax.set_title("べき乗法・逆反復法・レイリー商反復の収束")
    ax.legend(loc="upper right", fontsize=8)
    return fig
