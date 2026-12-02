"""7 章: ばね・質点系の固有角振動数と固有モードの図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from vibration_modes import chain_matrices, natural_modes

import fig_common


def create_figure() -> Figure:
    """左に一様な系の固有角振動数と理論値、右に一様でない系の固有モードを描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, fig_common.HEIGHT))

    N = 10
    K, M = chain_matrices(np.ones(N), np.ones(N + 1))
    omega, _ = natural_modes(K, M)
    t = np.linspace(0, N + 1, 200)
    ax1.plot(t, 2.0 * np.sin(t * np.pi / (2 * (N + 1))), color=fig_common.GRAY, linestyle="--",
             label=r"理論値 $2\sqrt{k/m}\,\sin(j\pi / 2(N+1))$")
    ax1.plot(np.arange(1, N + 1), omega, "o", color=fig_common.BLUE, label="scipy.linalg.eigh(K, M)")
    ax1.set_xlabel("モードの番号 j")
    ax1.set_ylabel(r"固有角振動数 $\omega_j$")
    ax1.set_title(f"一様な系（N = {N}、m = k = 1）", fontsize=10)
    ax1.legend(fontsize=8, loc="lower right")

    masses = np.array([1.0, 1.0, 4.0, 1.0, 1.0])
    springs = np.array([1.0, 2.0, 2.0, 2.0, 2.0, 1.0])
    K, M = chain_matrices(masses, springs)
    omega, V = natural_modes(K, M)
    pos = np.arange(0, len(masses) + 2)  # 壁（両端）を含む位置
    for i in range(len(masses)):
        v = V[:, i] / np.max(np.abs(V[:, i]))
        v = v if v[0] > 0 else -v
        y = np.concatenate([[0.0], v, [0.0]]) - 2.5 * i  # モードごとに縦にずらして描く
        ax2.plot(pos, y, "-", color=fig_common.COLORS[i], linewidth=1.0)
        ax2.plot(pos[1:-1], y[1:-1], "o", color=fig_common.COLORS[i], markersize=6)
        ax2.plot(pos[3], y[3], "o", color=fig_common.COLORS[i], markersize=11)  # 重い質点（4 倍）
        ax2.annotate(rf"$\omega_{i + 1} = {omega[i]:.3f}$", (len(masses) + 1.2, -2.5 * i), fontsize=9,
                     va="center")
        ax2.axhline(-2.5 * i, color=fig_common.GRAY, linewidth=0.5)
    ax2.set_xlim(-0.3, len(masses) + 3.0)
    ax2.set_xticks(pos, ["壁", "1", "2", "3", "4", "5", "壁"])
    ax2.set_yticks([])
    ax2.set_xlabel("質点の番号（大きい丸は質量 4 の質点）")
    ax2.set_title("一様でない系の固有モード（変位、最大振幅を 1 に正規化）", fontsize=10)
    fig.tight_layout()
    return fig
