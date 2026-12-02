"""9 章: リッジ回帰の正則化パラメータの効果の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from polynomial_fit import NOISE, design_matrix, load_datasets, rmse, true_function
from ridge_regression import ridge_solve


def create_figure() -> Figure:
    """左: 15 次の多項式の当てはめ（lambda ごと）、右: lambda と訓練誤差・検証誤差."""
    degree = 15
    x_train, y_train, x_val, y_val = load_datasets()
    A = design_matrix(x_train, degree)
    x = np.linspace(0.0, 1.0, 500)
    Ax = design_matrix(x, degree)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, 3.6))
    ax1.plot(x, true_function(x), color=fig_common.GRAY, linestyle=":", label="真の関数")
    for k, color in [(-8, fig_common.ORANGE), (-2, fig_common.BLUE), (0, fig_common.GREEN)]:
        ax1.plot(x, Ax @ ridge_solve(A, y_train, 10.0**k), color=color, label=rf"$\lambda = 10^{{{k}}}$")
    ax1.plot(x_train, y_train, "o", color="black", markersize=4, label="訓練データ")
    ax1.set_ylim(-2.0, 2.0)
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$y$")
    ax1.legend(fontsize=8, loc="lower left")

    lams = 10.0 ** np.arange(-12.0, 2.01, 0.5)
    A_val = design_matrix(x_val, degree)
    e_train, e_val = [], []
    for lam in lams:
        c = ridge_solve(A, y_train, float(lam))
        e_train.append(rmse(A @ c, y_train))
        e_val.append(rmse(A_val @ c, y_val))
    ax2.loglog(lams, e_train, "o-", markersize=3, label="訓練 RMSE")
    ax2.loglog(lams, e_val, "s-", markersize=3, label="検証 RMSE")
    ax2.axhline(NOISE, color=fig_common.GRAY, linestyle="--", linewidth=0.8, label="雑音の標準偏差")
    ax2.set_xlabel(r"正則化パラメータ $\lambda$")
    ax2.set_ylabel("RMSE")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
