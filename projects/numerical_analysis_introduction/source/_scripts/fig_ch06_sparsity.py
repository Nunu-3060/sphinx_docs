"""6 章: 5 点差分の格子点の番号付けと係数行列の非零要素の配置の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from sparse_poisson_matrix import poisson_matrix_2d

import fig_common


def create_figure() -> Figure:
    """左に格子と 5 点差分の形、右に係数行列の非零要素の配置を描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT * 1.1))

    # 左: n = 4 の格子点の番号（x 方向が先）と 5 点差分の形
    n = 4
    for j in range(n):
        for i in range(n):
            k = j * n + i
            ax1.plot(i + 1, j + 1, "o", color=fig_common.GRAY, markersize=4)
            ax1.annotate(str(k), (i + 1, j + 1), textcoords="offset points", xytext=(5, 5), fontsize=9)
    ci, cj = 1, 2  # 中心の格子点（番号 9）の 0 始まりの添字
    ax1.plot([ci, ci + 2], [cj + 1, cj + 1], color=fig_common.BLUE, linewidth=1.5)
    ax1.plot([ci + 1, ci + 1], [cj, cj + 2], color=fig_common.BLUE, linewidth=1.5)
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ax1.plot(ci + 1 + di, cj + 1 + dj, "o", color=fig_common.BLUE, markersize=10)
    ax1.plot(ci + 1, cj + 1, "o", color=fig_common.RED, markersize=10)
    # 境界（u = 0）を四角で示す
    ax1.plot([0, n + 1, n + 1, 0, 0], [0, 0, n + 1, n + 1, 0], color="black", linewidth=1.0)
    ax1.set_xlim(-0.3, n + 1.3)
    ax1.set_ylim(-0.3, n + 1.3)
    ax1.set_aspect("equal")
    ax1.set_xticks(range(n + 2))
    ax1.set_yticks(range(n + 2))
    ax1.set_xlabel("x 方向の格子番号")
    ax1.set_ylabel("y 方向の格子番号")
    ax1.set_title("格子点の番号と 5 点差分（n = 4）", fontsize=10)

    # 右: n = 8（64 x 64）の行列の非零要素
    A = poisson_matrix_2d(8)
    ax2.spy(A.toarray(), markersize=2.5, color=fig_common.BLUE)
    ax2.set_title(f"係数行列の非零要素（n = 8、{A.shape[0]} × {A.shape[1]}、非零 {A.nnz} 個）", fontsize=10)
    ax2.grid(False)
    fig.tight_layout()
    return fig
