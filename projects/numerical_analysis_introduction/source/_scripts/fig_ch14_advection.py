"""14 章: 移流方程式の風上差分とラックス・ヴェンドロフ法の比較の図（数値拡散と数値振動）."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from advection_1d import (  # examples/ch14_pde/advection_1d.py
    advect,
    gaussian_pulse,
    square_pulse,
    step_lax_wendroff,
    step_upwind,
)
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """矩形パルスとガウス型パルスを 1 周期移流させた結果を描く（N = 200、nu = 0.8）."""
    n, nu = 200, 0.8
    x = np.arange(n) / n
    nsteps = round(n / nu)  # t = 1（1 周期）
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.2, 3.4), sharey=True)
    for ax, (title, init) in zip(axes, (("矩形パルス", square_pulse), ("ガウス型パルス", gaussian_pulse))):
        u0 = init(x)
        ax.plot(x, u0, color=fig_common.GRAY, label="厳密解")
        ax.plot(x, advect(u0, nu, nsteps, step_upwind), color=fig_common.ORANGE, label="風上差分")
        ax.plot(x, advect(u0, nu, nsteps, step_lax_wendroff), color=fig_common.GREEN,
                label="ラックス・ヴェンドロフ法")
        ax.set_title(f"{title}（t = 1、N = {n}、" + r"$\nu = 0.8$）", fontsize=10)
        ax.set_xlabel("x")
        ax.legend(fontsize=7, loc="upper right")
    axes[0].set_ylabel("u")
    axes[0].set_ylim(-0.3, 1.35)
    fig.tight_layout()
    return fig
