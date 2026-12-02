"""4 章: 単根と重根でのニュートン法の誤差の推移の比較."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from newton import newton

import fig_common


def create_figure() -> Figure:
    """x = 1 が単根・2 重根・3 重根の場合のニュートン法の誤差を片対数グラフに描く."""
    _, h1 = newton(lambda x: (x - 1.0) * (x + 2.0), lambda x: 2.0 * x + 1.0, 2.0)
    _, h2 = newton(
        lambda x: (x - 1.0) ** 2 * (x + 2.0), lambda x: 2.0 * (x - 1.0) * (x + 2.0) + (x - 1.0) ** 2, 2.0, tol=1e-10
    )
    _, h3 = newton(
        lambda x: (x - 1.0) ** 3 * (x + 2.0),
        lambda x: 3.0 * (x - 1.0) ** 2 * (x + 2.0) + (x - 1.0) ** 3,
        2.0,
        tol=1e-10,
    )
    fig, ax = plt.subplots()
    cases = [
        (h1, r"単根 $(x-1)(x+2)$", "o"),
        (h2, r"2 重根 $(x-1)^2(x+2)$", "s"),
        (h3, r"3 重根 $(x-1)^3(x+2)$", "^"),
    ]
    for hist, label, marker in cases:
        pts = [(k, abs(x - 1.0)) for k, x in enumerate(hist) if abs(x - 1.0) > 0.0]
        ax.semilogy([p[0] for p in pts], [p[1] for p in pts], marker=marker, markersize=4, label=label)
    ks = list(range(0, 61))
    ax.semilogy(ks, [0.5**k for k in ks], color=fig_common.GRAY, linestyle="--", linewidth=1.0, label=r"$(1/2)^k$")
    ax.semilogy(
        ks, [(2.0 / 3.0) ** k for k in ks], color=fig_common.GRAY, linestyle=":", linewidth=1.2, label=r"$(2/3)^k$"
    )
    ax.set_xlabel(r"反復回数 $k$")
    ax.set_ylabel(r"誤差 $|x_k - 1|$")
    ax.set_ylim(1e-16, 10.0)
    ax.set_xlim(-1, 60)
    ax.legend(fontsize=8)
    return fig
