"""9 章: 多項式近似の次数と過学習の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from polynomial_fit import NOISE, fit_polynomial, load_datasets, predict, rmse, true_function


def create_figure() -> Figure:
    """左: 次数 1・3・12 の当てはめ、右: 次数と訓練誤差・検証誤差."""
    x_train, y_train, x_val, y_val = load_datasets()
    x = np.linspace(0.0, 1.0, 500)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, 3.6))
    ax1.plot(x, true_function(x), color=fig_common.GRAY, linestyle=":", label="真の関数")
    for degree, color in [(1, fig_common.GREEN), (3, fig_common.BLUE), (12, fig_common.ORANGE)]:
        ax1.plot(x, predict(fit_polynomial(x_train, y_train, degree), x), color=color, label=f"{degree} 次")
    ax1.plot(x_train, y_train, "o", color="black", markersize=4, label="訓練データ")
    ax1.set_ylim(-2.0, 2.0)
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$y$")
    ax1.legend(fontsize=8, loc="lower left")

    degrees = np.arange(0, 16)
    e_train, e_val = [], []
    for d in degrees:
        c = fit_polynomial(x_train, y_train, int(d))
        e_train.append(rmse(predict(c, x_train), y_train))
        e_val.append(rmse(predict(c, x_val), y_val))
    ax2.semilogy(degrees, e_train, "o-", markersize=3, label="訓練 RMSE")
    ax2.semilogy(degrees, e_val, "s-", markersize=3, label="検証 RMSE")
    ax2.axhline(NOISE, color=fig_common.GRAY, linestyle="--", linewidth=0.8, label="雑音の標準偏差")
    ax2.set_xlabel("多項式の次数")
    ax2.set_ylabel("RMSE")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
