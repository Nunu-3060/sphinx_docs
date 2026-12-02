"""14 章: 熱方程式と移流方程式の各スキームの増幅率の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from von_neumann import (  # examples/ch14_pde/von_neumann.py
    g_advection_ftcs,
    g_heat_ftcs,
    g_heat_theta,
    g_lax_wendroff,
    g_upwind,
)

import fig_common


def create_figure() -> Figure:
    """左に熱方程式の G、右に移流方程式の |G| を描く."""
    theta = np.linspace(0.0, np.pi, 400)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.2, 3.6))

    # 熱方程式: G は実数なので、符号も含めて描く
    ax1.axhspan(-1.0, 1.0, color=fig_common.GRAY, alpha=0.1)
    ax1.plot(theta, g_heat_ftcs(theta, 0.4).real, color=fig_common.BLUE, label="FTCS r = 0.4")
    ax1.plot(theta, g_heat_ftcs(theta, 0.55).real, color=fig_common.BLUE, linestyle="--", label="FTCS r = 0.55")
    ax1.plot(theta, g_heat_theta(theta, 5.0, 1.0).real, color=fig_common.GREEN, label="後退オイラー r = 5")
    ax1.plot(theta, g_heat_theta(theta, 5.0, 0.5).real, color=fig_common.RED, label="CN r = 5")
    ax1.plot(theta, np.exp(-5.0 * theta**2), color=fig_common.GRAY, linestyle=":", label="厳密 r = 5")
    ax1.set_xlabel(r"$\theta = k\,\Delta x$")
    ax1.set_ylabel(r"$G(\theta)$")
    ax1.set_title("熱方程式")
    ax1.set_ylim(-1.4, 1.1)
    ax1.legend(fontsize=7, loc="lower left")

    # 移流方程式: |G| を描く（nu = 0.8）
    nu = 0.8
    ax2.axhline(1.0, color=fig_common.GRAY, linewidth=0.8)
    ax2.plot(theta, np.abs(g_advection_ftcs(theta, nu)), color=fig_common.BLUE, label="FTCS（中心差分）")
    ax2.plot(theta, np.abs(g_upwind(theta, nu)), color=fig_common.ORANGE, label="風上差分")
    ax2.plot(theta, np.abs(g_lax_wendroff(theta, nu)), color=fig_common.GREEN, label="ラックス・ヴェンドロフ法")
    ax2.set_xlabel(r"$\theta = k\,\Delta x$")
    ax2.set_ylabel(r"$|G(\theta)|$")
    ax2.set_title(r"移流方程式（$\nu = 0.8$）")
    ax2.set_ylim(0.0, 1.4)
    ax2.legend(fontsize=7, loc="lower left")
    for ax in (ax1, ax2):
        ax.set_xlim(0.0, np.pi)
        ax.set_xticks([0, np.pi / 2, np.pi], ["0", r"$\pi/2$", r"$\pi$"])
    fig.tight_layout()
    return fig
