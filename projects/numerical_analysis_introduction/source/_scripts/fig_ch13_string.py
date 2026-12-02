"""13 章: 弦の振動の固有値問題の差分近似（固有値の精度とモードの形）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from bvp_string_eigen import string_eigen
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """左: 固有値の差分近似と厳密値、右: 低次のモードの固有ベクトルを描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.0))
    n = 50
    x, lam, V = string_eigen(n)
    k = np.arange(1, n)
    ax1.plot(k, (k * np.pi) ** 2, color=fig_common.GRAY, label=r"厳密 $(k\pi)^2$")
    ax1.plot(k, lam, "o", color=fig_common.BLUE, markersize=3, label=f"差分近似（n = {n}）")
    ax1.plot(k, np.full_like(lam, 4.0 * n**2), ":", color=fig_common.RED, label=r"上限 $4/h^2$")
    ax1.set_xlabel("モードの番号 $k$")
    ax1.set_ylabel(r"固有値 $\lambda_k$")
    ax1.set_title("番号の大きいモードほど固有値の誤差が大きい", fontsize=10)
    ax1.legend(fontsize=8)
    xx = np.linspace(0.0, 1.0, 200)
    for j in range(3):
        color = fig_common.COLORS[j]
        s = np.sin((j + 1) * np.pi * x)
        v = V[:, j] * np.sign(V[0, j]) * np.linalg.norm(s)
        ax2.plot(xx, np.sin((j + 1) * np.pi * xx), color=color, linewidth=1.0)
        ax2.plot(np.r_[0.0, x, 1.0], np.r_[0.0, v, 0.0], "o", color=color, markersize=2.5,
                 label=f"第 {j + 1} モード")
    ax2.set_xlabel("$x$")
    ax2.set_ylabel("$u$")
    ax2.set_title(r"固有ベクトル（点）と $\sin(k\pi x)$（線）", fontsize=10)
    ax2.legend(fontsize=8, loc="lower left")
    fig.tight_layout()
    return fig
