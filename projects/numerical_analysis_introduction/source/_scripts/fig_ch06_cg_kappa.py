"""6 章: 条件数と反復回数の関係（最急降下法・共役勾配法・前処理付き共役勾配法）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from cg_condition_number import condition_experiment
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """格子を細かくしたときの条件数と反復回数を両対数グラフに描く."""
    rows = condition_experiment()
    kappa = np.array([r.kappa for r in rows])
    fig, ax = plt.subplots()
    sd_rows = [r for r in rows if r.sd >= 0]
    ax.loglog([r.kappa for r in sd_rows], [r.sd for r in sd_rows], "v-", color=fig_common.PURPLE, label="最急降下法")
    ax.loglog(kappa, [r.cg for r in rows], "o-", color=fig_common.BLUE, label="共役勾配法")
    ax.loglog(kappa, [r.ssor1 for r in rows], "s-", color=fig_common.GREEN, label=r"SSOR 前処理（$\omega = 1$）")
    ax.loglog(kappa, [r.ssor_tuned for r in rows], "D-", color=fig_common.RED,
              label=r"SSOR 前処理（$\omega = 2/(1 + 2\sin\pi h)$）")
    fig_common.loglog_slope(ax, 800.0, 3000.0, 1.0, length=8.0, label="傾き 1, 1/2, 1/4 の目安")
    fig_common.loglog_slope(ax, 800.0, 40.0, 0.5, length=8.0)
    fig_common.loglog_slope(ax, 800.0, 15.0, 0.25, length=8.0)
    ax.set_xlabel(r"条件数 $\kappa(A)$")
    ax.set_ylabel("反復回数（相対残差 < 1e-8）")
    ax.set_title("条件数と反復回数（n = 8, 16, 32, 64, 128）")
    ax.legend(loc="upper left", fontsize=8)
    return fig
