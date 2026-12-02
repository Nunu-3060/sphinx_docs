"""12 章: イベント検出で求めたボールの最高点と着地点の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from ode_events import throw

import fig_common


def create_figure() -> Figure:
    """仰角を変えたボールの軌道と、イベントで検出した最高点・着地点を描く."""
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 3.0))
    for k, angle in enumerate([30.0, 40.0, 50.0]):
        sol = throw(30.0, angle)
        color = fig_common.COLORS[k]
        tt = np.linspace(0.0, sol.t[-1], 300)
        Y = sol.sol(tt)  # 密出力で滑らかな軌道を描く
        ax.plot(Y[0], Y[1], color=color, label=f"仰角 {angle:.0f} 度")
        top, land = sol.y_events[1][0], sol.y_events[0][0]
        ax.plot(top[0], top[1], "^", color=color)
        ax.plot(land[0], land[1], "o", color=color)
    ax.plot([], [], "^", color=fig_common.GRAY, label="最高点（vz = 0）")
    ax.plot([], [], "o", color=fig_common.GRAY, label="着地（z = 0）")
    ax.set_xlabel("水平距離 x [m]")
    ax.set_ylabel("高さ z [m]")
    ax.set_aspect("equal")
    ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.02, 1.0))
    return fig
