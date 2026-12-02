"""6 章: 各反復法の相対残差の推移の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
from cg_condition_number import tuned_ssor_omega
from conjugate_gradient import conjugate_gradient, ssor_preconditioner, steepest_descent
from jacobi_gauss_seidel import gauss_seidel, jacobi
from matplotlib.figure import Figure
from sor import optimal_omega, sor
from sparse_poisson_matrix import poisson_matrix_2d, poisson_rhs_2d

import fig_common


def create_figure() -> Figure:
    """n = 32 の 2 次元ポアソン方程式での相対残差の推移を、全体と拡大の 2 つのグラフで描く."""
    n = 32
    A = poisson_matrix_2d(n)
    b, _ = poisson_rhs_2d(n)
    w_sor = optimal_omega(n)
    w_ssor = tuned_ssor_omega(n)
    histories = [
        ("ヤコビ法", jacobi(A, b)[1], fig_common.GRAY),
        ("ガウス・ザイデル法", gauss_seidel(A, b)[1], fig_common.BROWN),
        ("最急降下法", steepest_descent(A, b).residuals, fig_common.PURPLE),
        (f"SOR 法（ω = {w_sor:.3f}）", sor(A, b, w_sor)[1], fig_common.GREEN),
        ("共役勾配法", conjugate_gradient(A, b).residuals, fig_common.BLUE),
        (f"SSOR 前処理付き共役勾配法（ω = {w_ssor:.3f}）",
         conjugate_gradient(A, b, M_inv=ssor_preconditioner(A, w_ssor)).residuals, fig_common.RED),
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, fig_common.HEIGHT * 1.1))
    for name, hist, color in histories:
        ax1.semilogy(hist, label=name, color=color)
        ax2.semilogy(hist[:301], label=name, color=color)
    ax1.set_title(f"全体（n = {n}、未知数 {n * n}）")
    ax2.set_title("最初の 300 回の拡大")
    ax2.set_xlim(0, 300)
    for ax in (ax1, ax2):
        ax.set_xlabel("反復回数 k")
        ax.set_ylabel(r"相対残差 $\|\mathbf{b} - A\mathbf{x}_k\| / \|\mathbf{b}\|$")
        ax.set_ylim(1e-9, 3.0)
    ax2.legend(loc="lower right", fontsize=8)
    fig.tight_layout()
    return fig
