"""7 章: べき乗法の固有値の誤差の推移と固有値の比の関係の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from power_method import power_method, symmetric_test_matrix

import fig_common


def create_figure() -> Figure:
    """|λ2/λ1| = 0.5, 0.8, 0.95 の対称行列でべき乗法の固有値の誤差を描き、r^{2k} の目安と比べる."""
    fig, ax = plt.subplots()
    iterations = 120
    for r, color in ((0.5, fig_common.BLUE), (0.8, fig_common.ORANGE), (0.95, fig_common.GREEN)):
        lam = np.array([1.0, r, 0.4 * r, 0.3 * r, 0.1 * r])
        A = symmetric_test_matrix(lam, seed=2)
        res = power_method(A, np.ones(len(lam)), maxiter=iterations, tol=0.0)  # tol = 0 で毎回最後まで反復する
        err = np.abs(np.array(res.history) - lam[0])
        k = np.arange(len(err))
        ax.semilogy(k, np.maximum(err, 1e-17), color=color, label=rf"$|\lambda_2/\lambda_1| = {r}$")
        ax.semilogy(k, err[0] * r ** (2 * k), color=color, linestyle="--", linewidth=1.0)
    ax.plot([], [], color=fig_common.GRAY, linestyle="--", label=r"目安 $|\lambda_2/\lambda_1|^{2k}$")
    ax.set_ylim(1e-17, 10)
    ax.set_xlabel("反復回数 k")
    ax.set_ylabel(r"固有値の誤差 $|\mu_k - \lambda_1|$")
    ax.set_title("べき乗法の収束（対称行列、固有値はレイリー商で推定）")
    ax.legend(loc="upper right")
    return fig
