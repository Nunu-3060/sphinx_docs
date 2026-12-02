"""8 章: ルンゲ現象（等間隔の節点とチェビシェフ点の比較）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from lagrange import chebyshev_nodes
from runge_phenomenon import equispaced_nodes, interpolate, runge


def create_figure() -> Figure:
    """ルンゲ関数を 10 次・16 次で補間した結果を節点の選び方ごとに描く."""
    x = np.linspace(-1.0, 1.0, 2001)
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, 3.6), sharey=True)
    for ax, (title, nodes) in zip(axes, [("等間隔の節点", equispaced_nodes), ("チェビシェフ点", chebyshev_nodes)]):
        ax.plot(x, runge(x), color="black", linewidth=1.5, label="$f(x)$")
        for n, color in [(10, fig_common.BLUE), (16, fig_common.ORANGE)]:
            xn = nodes(n)
            ax.plot(x, interpolate(xn, x), color=color, label=f"{n} 次")
            ax.plot(xn, runge(xn), "o", color=color, markersize=3)
        ax.set_title(title)
        ax.set_xlabel("$x$")
        ax.set_ylim(-1.5, 2.2)
        ax.legend(loc="upper center")
    axes[0].set_ylabel("$y$")
    return fig
