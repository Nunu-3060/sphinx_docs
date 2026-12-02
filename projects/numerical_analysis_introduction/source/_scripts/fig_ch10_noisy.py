"""10 章: ノイズを含むデータの微分（差分によるノイズの増幅と平滑化の効果）."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from noisy_derivative import central_diff_data, make_data, savgol_derivative, spline_derivative

import fig_common


def create_figure() -> Figure:
    """データと、各方法で求めた導関数を描く."""
    x, y, dy = make_data()
    dx = float(x[1] - x[0])
    fig, axes = plt.subplots(2, 1, figsize=(fig_common.WIDTH, 6.0), sharex=True)
    axes[0].plot(x, y, ".", markersize=3, color=fig_common.GRAY, label="データ（sin x + ノイズ）")
    axes[0].plot(x, np.sin(x), color="black", linewidth=1.0, label="sin x")
    axes[0].set_ylabel(r"$y$")
    axes[0].legend(loc="upper right")
    axes[1].plot(x, central_diff_data(y, dx, 1), color=fig_common.GRAY, linewidth=0.8,
                 label=f"中心差分（h = {dx:.3f}）")
    axes[1].plot(x, savgol_derivative(y, dx), color=fig_common.ORANGE, label="サビツキー・ゴレイ法")
    axes[1].plot(x, spline_derivative(x, y), color=fig_common.BLUE, linestyle="--", label="平滑化スプライン")
    axes[1].plot(x, dy, color="black", linewidth=1.0, label="厳密な導関数 cos x")
    axes[1].set_xlabel(r"$x$")
    axes[1].set_ylabel(r"$dy/dx$")
    axes[1].set_ylim(-1.8, 1.8)
    axes[1].legend(loc="upper center", ncol=2, fontsize=8)
    return fig
