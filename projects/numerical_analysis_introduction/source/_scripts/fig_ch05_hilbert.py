"""5 章: ヒルベルト行列の条件数と、解の相対誤差・相対残差."""

from __future__ import annotations

import matplotlib.pyplot as plt
from hilbert_condition import EPS, hilbert_experiment
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """n = 2, ..., 13 について、条件数・κε・相対誤差・相対残差を片対数グラフに描く."""
    ns = list(range(2, 14))
    data = [hilbert_experiment(n) for n in ns]
    kappa = [d[0] for d in data]
    floor = 1e-18  # 残差 0 を対数軸に描くための下限
    fig, ax = plt.subplots()
    ax.semilogy(ns, kappa, "o-", markersize=4, label=r"条件数 $\kappa_2(H_n)$")
    ax.semilogy(ns, [k * EPS for k in kappa], color=fig_common.GRAY, linestyle="--", linewidth=1.0,
                label=r"$\kappa_2(H_n)\,\varepsilon_{\mathrm{mach}}$")
    ax.semilogy(ns, [d[1] for d in data], "s-", markersize=4, label="解の相対誤差")
    ax.semilogy(ns, [max(d[2], floor) for d in data], "^-", markersize=4, label="相対残差（0 は下端に描いた）")
    ax.axhline(1.0 / EPS, color=fig_common.RED, linestyle=":", linewidth=1.0)
    ax.text(8.0, 1.0 / EPS * 5, r"$1/\varepsilon_{\mathrm{mach}}$", color=fig_common.RED)
    ax.set_xlabel(r"行列の大きさ $n$")
    ax.set_ylim(floor / 2, 1e22)
    ax.legend(loc="upper left", fontsize=8)
    return fig
