"""13 章: 差分法の格子と仮想点の模式図."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """格子点 x_0, ..., x_n と、ノイマン条件のための仮想点 x_{n+1} を描く."""
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 1.8))
    n = 6
    ax.plot([0, n], [0, 0], color="k", linewidth=1.2)
    ax.plot([n, n + 1], [0, 0], color=fig_common.GRAY, linewidth=1.2, linestyle="--")
    labels = ["$x_0 = 0$\n（既知 $u_0 = \\alpha$）", "$x_1$", "$x_2$", "$x_3$", r"$\cdots$", "$x_{n-1}$",
              "$x_n = 1$\n（未知）"]
    for i, label in enumerate(labels):
        color = fig_common.RED if i == 0 else fig_common.BLUE
        ax.plot(i, 0, "o", color=color, markersize=9)
        ax.text(i, -0.25, label, ha="center", va="top", fontsize=9)
    ax.plot(n + 1, 0, "o", markerfacecolor="white", markeredgecolor=fig_common.GRAY, markersize=9)
    ax.text(n + 1, -0.25, "$x_{n+1}$\n(仮想点)", ha="center", va="top", fontsize=9, color=fig_common.GRAY)
    ax.annotate("", xy=(1, 0.18), xytext=(0, 0.18), arrowprops={"arrowstyle": "<->"})
    ax.text(0.5, 0.25, "$h$", ha="center", va="bottom")
    ax.text(n, 0.25, "$u'(1) = g$", ha="center", va="bottom", color=fig_common.BLUE)
    ax.set_xlim(-0.6, n + 1.6)
    ax.set_ylim(-0.9, 0.5)
    ax.axis("off")
    return fig
