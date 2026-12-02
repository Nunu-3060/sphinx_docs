"""6 章: 2 次形式の等高線上での最急降下法と共役勾配法の軌跡の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from conjugate_gradient import conjugate_gradient, steepest_descent
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """条件数 10 の 2 x 2 の対称正定値行列で、2 つの手法の近似解の動きを比べる."""
    # 固有値 1 と 10 の対角行列を 30 度回転して作る
    theta = np.pi / 6
    Q = np.array([[np.cos(theta), -np.sin(theta)], [np.sin(theta), np.cos(theta)]])
    A = Q @ np.diag([1.0, 10.0]) @ Q.T
    x_star = np.array([1.0, 0.5])
    b = A @ x_star
    x0 = x_star + Q @ np.array([-2.4, 0.3])  # 固有ベクトルの座標で (-2.4, 0.3) だけずらした初期値
    sd = steepest_descent(A, b, x0=x0, rtol=1e-6, store_iterates=True)
    cg = conjugate_gradient(A, b, x0=x0, rtol=1e-12, store_iterates=True)

    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, fig_common.WIDTH * 0.75))
    g1, g2 = np.meshgrid(np.linspace(-1.6, 1.6, 300), np.linspace(-1.1, 1.3, 300))
    pts = np.stack([g1.ravel(), g2.ravel()])
    phi = 0.5 * np.sum(pts * (A @ pts), axis=0) - b @ pts  # φ(x) = x^T A x / 2 - b^T x
    phi_min = -0.5 * float(b @ x_star)
    levels = phi_min + np.array([0.02, 0.1, 0.3, 0.7, 1.4, 2.5, 4.0, 6.0, 9.0])
    ax.contour(g1, g2, phi.reshape(g1.shape), levels=levels, colors=fig_common.GRAY, linewidths=0.7,
               negative_linestyles="solid")
    p_sd = np.array(sd.iterates)
    p_cg = np.array(cg.iterates)
    ax.plot(p_sd[:, 0], p_sd[:, 1], "o-", color=fig_common.ORANGE, markersize=3,
            label=f"最急降下法（{len(sd.iterates) - 1} 回で相対残差 < 1e-6）")
    ax.plot(p_cg[:, 0], p_cg[:, 1], "s-", color=fig_common.BLUE, markersize=5, linewidth=2,
            label=f"共役勾配法（{len(cg.iterates) - 1} 回で解に到達）")
    ax.plot(x_star[0], x_star[1], "*", color=fig_common.RED, markersize=14, label=r"解 $\mathbf{x}^*$")
    ax.plot(x0[0], x0[1], "o", color="black", markersize=6, label=r"初期値 $\mathbf{x}_0$")
    ax.set_aspect("equal")
    ax.set_xlabel(r"$x_1$")
    ax.set_ylabel(r"$x_2$")
    ax.set_title(r"$\phi(\mathbf{x}) = \frac{1}{2}\mathbf{x}^{\top}A\mathbf{x} - \mathbf{b}^{\top}\mathbf{x}$ の等高線"
                 r"（$\kappa(A) = 10$）")
    ax.legend(loc="upper left", fontsize=8)
    return fig
