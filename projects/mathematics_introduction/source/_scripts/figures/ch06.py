"""第 6 章 数学基礎論 の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from figures import common  # noqa: F401


def diagonal_argument() -> Figure:
    """カントールの対角線論法 (0 と 1 の無限列の表と、対角線を反転した列)."""
    rows = 7
    cols = 9
    rng = np.random.default_rng(6)
    table = rng.integers(0, 2, size=(rows, cols))

    fig, ax = plt.subplots(figsize=(8, 5.6))
    for i in range(rows):
        ax.text(-0.9, -i, f'$s_{{{i + 1}}}$ =', ha='right', va='center', fontsize=13)
        for j in range(cols):
            on_diagonal = i == j
            if on_diagonal:
                ax.add_patch(Rectangle((j - 0.4, -i - 0.4), 0.8, 0.8, color='tab:orange', alpha=0.35))
            ax.text(j, -i, str(table[i, j]), ha='center', va='center', fontsize=14,
                    color='black')
        ax.text(cols - 0.3, -i, r'$\cdots$', ha='left', va='center', fontsize=13)
    ax.text(3, -rows + 0.15, r'$\vdots$', ha='center', va='center', fontsize=14)

    y_new = -rows - 1.0
    ax.text(-0.9, y_new, '$t$ =', ha='right', va='center', fontsize=13, color='tab:red')
    for j in range(min(rows, cols)):
        flipped = 1 - int(table[j, j])
        ax.add_patch(Rectangle((j - 0.4, y_new - 0.4), 0.8, 0.8, color='tab:red', alpha=0.2))
        ax.text(j, y_new, str(flipped), ha='center', va='center', fontsize=14, color='tab:red')
    ax.text(min(rows, cols) - 0.3, y_new, r'$\cdots$', ha='left', va='center', fontsize=13, color='tab:red')
    ax.text(-2.2, y_new - 1.1, '$t$ の第 $n$ 桁は $s_n$ の第 $n$ 桁（対角線上）を反転したもの。\n'
            'よって $t$ はどの $s_n$ とも第 $n$ 桁で異なり、表のどの行にも現れない。',
            ha='left', va='center', fontsize=11)

    for j in range(cols):
        ax.text(j, 0.9, str(j + 1), ha='center', va='center', fontsize=10, color='gray')
    ax.text(-0.9, 0.9, '桁', ha='right', va='center', fontsize=10, color='gray')

    ax.set_xlim(-2.4, cols + 0.6)
    ax.set_ylim(y_new - 1.9, 1.4)
    ax.set_aspect('equal')
    ax.axis('off')
    ax.set_title('カントールの対角線論法：どんな一覧表にも載らない列 $t$ が作れる')
    fig.tight_layout()
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch06_diagonal_argument': diagonal_argument,
}
