"""9 章: 正規方程式で条件数が 2 乗になることを示す図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from least_squares import solve_normal, solve_qr, solve_svd, vandermonde


def create_figure() -> Figure:
    """左: cond(A) と cond(A^T A)、右: 3 つの解法の相対誤差（次数に対して）."""
    x = np.linspace(0.0, 1.0, 100)
    degrees = np.arange(1, 17)
    cond_a, cond_g = [], []
    errs: dict[str, list[float]] = {"正規方程式": [], "QR 分解": [], "lstsq（SVD）": []}
    for d in degrees:
        A = vandermonde(x, int(d))
        c_true = np.ones(d + 1)
        b = A @ c_true
        cond_a.append(float(np.linalg.cond(A)))
        cond_g.append(float(np.linalg.cond(A.T @ A)))
        for e, solver in zip(errs.values(), (solve_normal, solve_qr, solve_svd)):
            c = solver(A, b)
            # 誤差がちょうど 0 になると片対数グラフに描けないので下限を設ける
            e.append(max(float(np.linalg.norm(c - c_true) / np.linalg.norm(c_true)), 1e-17))
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, 3.6))
    ax1.semilogy(degrees, cond_a, "o-", markersize=3, label=r"$\mathrm{cond}(A)$")
    ax1.semilogy(degrees, cond_g, "s-", markersize=3, label=r"$\mathrm{cond}(A^{\mathrm{T}}A)$")
    ax1.semilogy(degrees, np.array(cond_a) ** 2, ":", color=fig_common.GRAY, label=r"$\mathrm{cond}(A)^2$")
    ax1.axhline(1.0 / np.finfo(float).eps, color=fig_common.RED, linewidth=0.8, linestyle="--",
                label=r"$1/\varepsilon_{\mathrm{mach}}$")
    ax1.set_xlabel("多項式の次数")
    ax1.set_ylabel("条件数")
    ax1.legend(fontsize=8)
    for (name, e), marker in zip(errs.items(), ["o", "s", "^"]):
        ax2.semilogy(degrees, e, marker=marker, markersize=3, label=name)
    for ax in (ax1, ax2):
        ax.set_xticks(range(2, 17, 2))
    ax2.set_xlabel("多項式の次数")
    ax2.set_ylabel("係数の相対誤差")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
