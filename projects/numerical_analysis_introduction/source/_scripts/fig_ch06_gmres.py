"""6 章: 移流拡散方程式の非対称な行列での GMRES 法の残差の推移の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from gmres_convection import convection_diffusion_matrix, ilu_preconditioner, solve_with_gmres
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """リスタートの長さと ILU 前処理の有無で GMRES 法の残差の推移を比べる."""
    n = 64
    A = convection_diffusion_matrix(n, 50.0)
    b = np.ones(n * n)
    fig, ax = plt.subplots()
    cases = [
        ("前処理なし、restart = 20", None, 20, fig_common.GRAY),
        ("前処理なし、restart = 200", None, 200, fig_common.BLUE),
        ("ILU 前処理（drop_tol = 1e-1）", ilu_preconditioner(A, 1e-1), 20, fig_common.ORANGE),
        ("ILU 前処理（drop_tol = 1e-2）", ilu_preconditioner(A, 1e-2), 20, fig_common.RED),
    ]
    for name, M, restart, color in cases:
        _, _, hist = solve_with_gmres(A, b, M=M, restart=restart)
        ax.semilogy(np.arange(1, len(hist) + 1), hist, color=color, label=name)
    ax.set_xlabel("反復回数（内側の反復の通し番号）")
    ax.set_ylabel("相対残差（前処理付きは前処理した残差）")
    ax.set_title(r"GMRES 法の収束（移流拡散方程式、n = 64、$\beta = 50$）")
    ax.legend()
    return fig
