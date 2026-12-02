"""5 章: ピボット選択の有無による解の誤差の比較（A = [[δ, 1], [1, 1]]）."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from gauss_elimination import gauss_elimination
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """δ を小さくしたときの、ピボット選択なし・ありの解の誤差を両対数グラフに描く."""
    deltas = 10.0 ** -np.arange(1.0, 20.5, 0.5)
    err_np = []
    err_pp = []
    for delta in deltas:
        A = np.array([[delta, 1.0], [1.0, 1.0]])
        b = np.array([1.0, 2.0])
        exact = np.array([1.0 / (1.0 - delta), (1.0 - 2.0 * delta) / (1.0 - delta)])
        err_np.append(np.max(np.abs(gauss_elimination(A, b, pivoting=False) - exact)))
        err_pp.append(np.max(np.abs(gauss_elimination(A, b, pivoting=True) - exact)))
    floor = 1e-17  # 誤差 0 を対数軸に描くための下限
    fig, ax = plt.subplots()
    ax.loglog(deltas, np.maximum(err_np, floor), "o-", markersize=4, label="ピボット選択なし")
    ax.loglog(deltas, np.maximum(err_pp, floor), "s-", markersize=4, label="部分ピボット選択あり")
    ax.loglog(deltas, 2.0**-52 / deltas, color=fig_common.GRAY, linestyle="--", linewidth=1.0,
              label=r"$\varepsilon_{\mathrm{mach}} / \delta$")
    ax.set_xlabel(r"左上の成分 $\delta$")
    ax.set_ylabel(r"解の誤差 $\|\hat{\mathbf{x}} - \mathbf{x}\|_\infty$")
    ax.set_ylim(1e-17, 1e2)
    ax.invert_xaxis()
    ax.legend(loc="upper left")
    return fig
