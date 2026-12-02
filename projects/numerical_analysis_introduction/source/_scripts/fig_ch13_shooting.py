"""13 章: シューティング法の試行の軌道とシューティング関数の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from bvp_shooting import U0, U1, residual, shoot
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """左: 初期勾配 s を変えた試行の軌道、右: シューティング関数 F(s) を描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.0))
    x = np.linspace(0.0, 1.0, 101)
    for s in [-2.0, -5.0, -8.0, -12.0, -20.0, -35.8585488]:
        _, Y = shoot(s, x)
        style = "-" if s in (-8.0, -35.8585488) else "--"
        ax1.plot(x, Y[0], style, label=f"s = {s:.2f}")
    ax1.plot([0.0, 1.0], [U0, U1], "ko", markersize=6)
    ax1.annotate("目標 u(1) = 1", xy=(1.0, U1), xytext=(0.62, 9.0), arrowprops={"arrowstyle": "->"})
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$u(x; s)$")
    ax1.set_title("試行の軌道（実線は境界条件を満たす解）", fontsize=10)
    ax1.legend(fontsize=8, loc="upper left")
    ss = np.linspace(-60.0, 0.0, 121)
    ax2.plot(ss, [residual(float(s)) for s in ss], color=fig_common.BLUE)
    ax2.axhline(0.0, color="k", linewidth=0.8)
    for root in [-8.0, -35.8585488]:
        ax2.plot(root, 0.0, "o", color=fig_common.RED)
    ax2.set_ylim(-10.0, 30.0)
    ax2.set_xlabel("初期勾配 $s = u'(0)$")
    ax2.set_ylabel("$F(s) = u(1; s) - 1$")
    ax2.set_title("シューティング関数（根が 2 つある）", fontsize=10)
    fig.tight_layout()
    return fig
