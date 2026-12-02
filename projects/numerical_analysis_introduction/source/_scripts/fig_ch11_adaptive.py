"""11 章: 適応型シンプソン積分が選んだ小区間."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from adaptive_simpson import CUSP, adaptive_simpson, cusp
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """sqrt(|x - 0.3|) と、tol = 1e-6 で採用された小区間の位置と幅を描く."""
    res = adaptive_simpson(cusp, 0.0, 1.0, 1e-6)
    xs = np.linspace(0.0, 1.0, 1001)
    fig, axes = plt.subplots(2, 1, figsize=(fig_common.WIDTH, 5.0), sharex=True,
                             gridspec_kw={"height_ratios": [1.3, 1.0]})
    ax = axes[0]
    ax.plot(xs, np.sqrt(np.abs(xs - CUSP)), color="black", linewidth=1.3, label=r"$f(x)=\sqrt{|x-0.3|}$")
    edges = sorted({a for a, _ in res.intervals} | {b for _, b in res.intervals})
    ax.plot(edges, np.zeros(len(edges)), "|", color=fig_common.BLUE, markersize=12, label="小区間の端点")
    ax.set_ylabel(r"$f(x)$")
    ax.set_ylim(-0.08, 1.15)
    ax.legend(loc="upper center", ncol=2)
    ax.set_title(f"許容誤差 1e-6: 小区間 {len(res.intervals)} 個、関数の評価 {res.evaluations} 回", fontsize=10)

    ax = axes[1]
    centers = [0.5 * (a + b) for a, b in res.intervals]
    widths = [b - a for a, b in res.intervals]
    ax.semilogy(centers, widths, "o", markersize=3, color=fig_common.BLUE)
    ax.set_xlabel(r"$x$")
    ax.set_ylabel("小区間の幅")
    return fig
