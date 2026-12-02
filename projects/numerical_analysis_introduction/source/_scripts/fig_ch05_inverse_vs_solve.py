"""5 章: 逆行列による解と solve による解の相対誤差・相対残差の比較."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from condition_bound import matrix_with_condition
from inverse_vs_solve import compare
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """条件数を変えた n = 100 の行列で、2 つの方法の誤差と残差を両対数グラフに描く."""
    rng = np.random.default_rng(2)
    n = 100
    kappas = 10.0 ** np.arange(1.0, 15.0, 1.0)
    rows = np.array([compare(matrix_with_condition(n, k, rng), rng.standard_normal(n)) for k in kappas])
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH, 3.4), sharex=True)
    ax1.loglog(kappas, rows[:, 0], "o-", markersize=4, label="逆行列を掛ける")
    ax1.loglog(kappas, rows[:, 1], "s-", markersize=4, label="solve（LU 分解）")
    ax1.loglog(kappas, kappas * 2.0**-52, color=fig_common.GRAY, linestyle="--", linewidth=1.0,
               label=r"$\kappa\,\varepsilon_{\mathrm{mach}}$")
    ax1.set_title("解の相対誤差", fontsize=10)
    ax1.set_xlabel(r"条件数 $\kappa(A)$")
    ax1.legend(fontsize=8)
    ax2.loglog(kappas, rows[:, 2], "o-", markersize=4, label="逆行列を掛ける")
    ax2.loglog(kappas, rows[:, 3], "s-", markersize=4, label="solve（LU 分解）")
    ax2.axhline(2.0**-52, color=fig_common.GRAY, linestyle=":", linewidth=1.0)
    ax2.set_title(r"相対残差 $\|b - A\hat{x}\| / (\|A\|\,\|\hat{x}\|)$", fontsize=10)
    ax2.set_xlabel(r"条件数 $\kappa(A)$")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
