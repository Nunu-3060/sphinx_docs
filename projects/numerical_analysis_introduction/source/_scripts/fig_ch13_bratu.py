"""13 章: ブラトゥ問題の 2 つの解と、解の分岐の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from bvp_bratu import bratu_exact, bratu_newton, bratu_theta, critical_theta
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """左: λ = 1 の 2 つの解、右: λ と max u の関係（折り返し点 λc）を描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.0))
    n = 20
    xx = np.linspace(0.0, 1.0, 200)
    xi = np.linspace(0.0, 1.0, n + 1)[1:-1]
    cases = [("下側の解", np.zeros(n - 1), False), ("上側の解", 4.0 * np.sin(np.pi * xi), True)]
    for k, (name, init, upper) in enumerate(cases):
        color = fig_common.COLORS[k]
        x, u, _ = bratu_newton(1.0, n, init)
        ax1.plot(xx, bratu_exact(xx, bratu_theta(1.0, upper)), color=color, linewidth=1.0)
        ax1.plot(x, u, "o", color=color, markersize=4, label=f"{name}（差分法 n = {n}）")
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$u$")
    ax1.set_title(r"$\lambda = 1$ の 2 つの解（線は厳密解）", fontsize=10)
    ax1.legend(fontsize=8)
    theta = np.linspace(0.01, 16.0, 400)
    lam = theta**2 / (2.0 * np.cosh(theta / 4.0) ** 2)
    umax = 2.0 * np.log(np.cosh(theta / 4.0))
    th_c = critical_theta()
    ax2.plot(lam, umax, color=fig_common.BLUE)
    lam_c = th_c**2 / (2.0 * np.cosh(th_c / 4.0) ** 2)
    ax2.plot(lam_c, 2.0 * np.log(np.cosh(th_c / 4.0)), "o", color=fig_common.RED)
    ax2.annotate(rf"$\lambda_c \approx {lam_c:.4f}$", xy=(lam_c, 2.0 * np.log(np.cosh(th_c / 4.0))),
                 xytext=(1.8, 3.2), arrowprops={"arrowstyle": "->"})
    ax2.axvline(1.0, color=fig_common.GRAY, linestyle=":", linewidth=1.0)
    ax2.set_xlabel(r"$\lambda$")
    ax2.set_ylabel(r"$\max u = u(1/2)$")
    ax2.set_title(r"解の分岐（$\lambda > \lambda_c$ では解が無い）", fontsize=10)
    fig.tight_layout()
    return fig
