"""4 章: 二分法で区間が半分ずつ狭まる様子の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from bisection import bisection
from matplotlib.figure import Figure

import fig_common


def f(x: float) -> float:
    """例題の関数 f(x) = x^2 - 2."""
    return x * x - 2.0


def create_figure() -> Figure:
    """f(x) = x^2 - 2 のグラフと、二分法の最初の 5 回の区間を描く."""
    _, history = bisection(f, 1.0, 2.0, tol=1e-10)
    fig, (ax_f, ax_i) = plt.subplots(
        2, 1, figsize=(fig_common.WIDTH, 5.0), sharex=True, gridspec_kw={"height_ratios": [3, 2]}
    )
    x = np.linspace(0.9, 2.1, 200)
    ax_f.plot(x, x**2 - 2.0, color=fig_common.BLUE, label=r"$f(x) = x^2 - 2$")
    ax_f.axhline(0.0, color="black", linewidth=0.8)
    ax_f.plot([np.sqrt(2.0)], [0.0], "o", color=fig_common.RED, label=r"解 $\sqrt{2}$")
    ax_f.plot([1.0, 2.0], [f(1.0), f(2.0)], "s", color=fig_common.ORANGE, label="初期区間の端点")
    ax_f.set_ylabel(r"$f(x)$")
    ax_f.legend(loc="upper left")
    # 区間 [a, b] を反復ごとに 1 段ずつ横線で描く
    a, b = 1.0, 2.0
    for k in range(5):
        c = history[k]
        ax_i.plot([a, b], [k, k], color=fig_common.BLUE, linewidth=3)
        ax_i.plot([c], [k], "o", color=fig_common.ORANGE)
        ax_i.text(2.05, k, f"k = {k + 1}", va="center", fontsize=9)
        if (f(a) < 0.0) == (f(c) < 0.0):
            a = c
        else:
            b = c
    ax_i.axvline(np.sqrt(2.0), color=fig_common.RED, linestyle="--", linewidth=1.0)
    ax_i.set_ylim(4.6, -0.6)
    ax_i.set_yticks([])
    ax_i.set_xlabel(r"$x$")
    ax_i.set_title("各反復の区間（青）と中点（橙）", fontsize=10)
    fig.tight_layout()
    return fig
