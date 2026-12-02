"""14 章: 時空間の格子と、熱方程式の各スキームのステンシルの図."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """FTCS・後退オイラー法・クランク・ニコルソン法のステンシルを並べて描く."""
    fig, axes = plt.subplots(1, 3, figsize=(fig_common.WIDTH * 1.2, 2.8))
    # 各スキームで使う点: (空間の添字のずれ, 時間の添字のずれ)
    stencils = {
        "FTCS（陽解法）": [(-1, 0), (0, 0), (1, 0), (0, 1)],
        "後退オイラー法（陰解法）": [(0, 0), (-1, 1), (0, 1), (1, 1)],
        "クランク・ニコルソン法": [(-1, 0), (0, 0), (1, 0), (-1, 1), (0, 1), (1, 1)],
    }
    for ax, (title, points) in zip(axes, stencils.items()):
        # 背景の格子点
        for j in range(-2, 3):
            for n in range(0, 2):
                ax.plot(j, n, "o", color=fig_common.GRAY, markersize=4, alpha=0.5)
        # 時刻 n + 1 の未知数（求める点）と、使う点
        for dj, dn in points:
            color = fig_common.ORANGE if dn == 1 else fig_common.BLUE
            ax.plot(dj, dn, "o", color=color, markersize=11, zorder=3)
            ax.plot([0, dj], [1, dn], color=fig_common.GRAY, linewidth=1.0, zorder=1)
        ax.set_title(title, fontsize=10)
        ax.set_xlim(-2.5, 2.5)
        ax.set_ylim(-0.6, 1.6)
        ax.set_xticks([-1, 0, 1], [r"$j-1$", r"$j$", r"$j+1$"])
        ax.set_yticks([0, 1], [r"$n$", r"$n+1$"])
        ax.grid(False)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    axes[0].set_ylabel("時刻の添字")
    axes[1].set_xlabel("空間の添字（青: 既知の値、橙: 未知の値）")
    fig.tight_layout()
    return fig
