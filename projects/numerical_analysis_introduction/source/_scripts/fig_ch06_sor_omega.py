"""6 章: SOR 法の緩和係数と反復回数の関係の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from sor import optimal_omega, sor_iterations

import fig_common


def create_figure() -> Figure:
    """n = 16, 32 で緩和係数を変えたときの反復回数を描き、理論上の最適値を縦線で示す."""
    fig, ax = plt.subplots()
    omegas = np.arange(1.0, 1.96, 0.05)
    for n, color in ((16, fig_common.BLUE), (32, fig_common.ORANGE)):
        w_opt = optimal_omega(n)
        ws = np.sort(np.append(omegas, w_opt))
        counts = sor_iterations(n, ws)
        label = rf"n = {n}（破線は $\omega_{{\mathrm{{opt}}}} = {w_opt:.3f}$）"
        ax.semilogy(ws, counts, "o-", color=color, markersize=4, label=label)
        ax.axvline(w_opt, color=color, linestyle="--", linewidth=1.0)
    ax.set_xlabel(r"緩和係数 $\omega$")
    ax.set_ylabel("反復回数（相対残差 < 1e-8）")
    ax.set_title("SOR 法の緩和係数と反復回数（2 次元ポアソン方程式）")
    ax.legend()
    return fig
