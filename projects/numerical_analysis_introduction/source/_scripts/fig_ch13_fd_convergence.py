"""13 章: フィンの問題の差分解と、境界条件の扱いによる収束次数の違いの図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from bvp_finite_difference import RightBC, exact_fin, solve_fin
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """左: 粗い格子の差分解と厳密解、右: 刻み幅に対する最大誤差を描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.0))
    xx = np.linspace(0.0, 1.0, 200)
    cases: list[tuple[RightBC, str, str]] = [
        ("dirichlet", "ディリクレ u(1) = 0", "o"),
        ("neumann_ghost", "ノイマン u'(1) = 0（仮想点）", "s"),
        ("neumann_onesided", "ノイマン u'(1) = 0（片側差分）", "^"),
    ]
    for k, (right, label, marker) in enumerate(cases):
        color = fig_common.COLORS[k]
        if right != "neumann_onesided":
            ax1.plot(xx, exact_fin(xx, right), color=color, linewidth=1.0)
        x, u = solve_fin(5, right)
        ax1.plot(x, u, marker, color=color, label=f"{label}、n = 5")
        ns = np.array([10, 20, 40, 80, 160, 320, 640])
        errs = [float(np.max(np.abs(u - exact_fin(x, right)))) for x, u in (solve_fin(int(n), right) for n in ns)]
        ax2.loglog(1.0 / ns, errs, marker=marker, color=color, label=label)
    fig_common.loglog_slope(ax2, 1.5e-3, 3e-4, 1.0, length=8.0)
    fig_common.loglog_slope(ax2, 1.5e-3, 5e-8, 2.0, length=8.0)
    ax2.text(1.4e-2, 2.4e-3, "傾き 1", color=fig_common.GRAY, va="center")
    ax2.text(1.4e-2, 3.2e-6, "傾き 2", color=fig_common.GRAY, va="center")
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$u$")
    ax1.set_title("差分解（点）と厳密解（線）", fontsize=10)
    ax1.legend(fontsize=8)
    ax2.set_xlabel("刻み幅 $h$")
    ax2.set_ylabel("最大誤差")
    ax2.set_title("格子を細かくしたときの誤差", fontsize=10)
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
