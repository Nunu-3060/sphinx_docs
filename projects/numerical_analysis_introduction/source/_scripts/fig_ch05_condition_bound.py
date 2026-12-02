"""5 章: 右辺の摂動に対する解の相対変化の比と条件数の関係."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from condition_bound import matrix_with_condition, random_ratios, worst_ratio
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """条件数を変えた行列で、ランダムな摂動と最悪の摂動での比を両対数グラフに描く."""
    rng = np.random.default_rng(1)
    n = 20
    kappas = 10.0 ** np.arange(0.0, 13.0, 1.0)
    fig, ax = plt.subplots()
    worst = []
    for i, kappa in enumerate(kappas):
        A = matrix_with_condition(n, kappa, rng)
        ratios = random_ratios(A, 100, rng)
        # 同じ κ の点が重ならないように横に少しずらす
        jitter = kappa * 10.0 ** rng.uniform(-0.15, 0.15, len(ratios))
        ax.loglog(jitter, ratios, ".", color=fig_common.BLUE, alpha=0.3, markersize=3,
                  label="ランダムな b, δb" if i == 0 else None)
        worst.append(worst_ratio(A))
    ax.loglog(kappas, worst, "s", color=fig_common.ORANGE, markersize=5, label="最悪の b, δb（特異ベクトルの方向）")
    ax.loglog(kappas, kappas, color=fig_common.GRAY, linestyle="--", linewidth=1.0, label=r"上界 $\kappa(A)$")
    ax.set_xlabel(r"条件数 $\kappa(A)$")
    ax.set_ylabel(r"$(\|\delta x\| / \|x\|) \,/\, (\|\delta b\| / \|b\|)$")
    ax.legend(loc="upper left", fontsize=8)
    return fig
