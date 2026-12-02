"""5 章: LU 分解の因子の非零構造（密行列と三重対角行列）."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from lu import lu_decompose
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """密行列と三重対角行列について A, L, U の非零成分の位置を描く."""
    n = 10
    rng = np.random.default_rng(0)
    dense = rng.standard_normal((n, n))
    tri = 4.0 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)
    fig, axes = plt.subplots(2, 3, figsize=(fig_common.WIDTH, 4.6))
    for row, (name, A) in enumerate([("密行列", dense), ("三重対角行列", tri)]):
        perm, L, U = lu_decompose(A)
        for col, (label, M) in enumerate([("PA", A[perm]), ("L", L), ("U", U)]):
            ax = axes[row, col]
            ax.spy(np.abs(M) > 1e-14, markersize=4, color=fig_common.BLUE)
            ax.set_title(f"{name}: {label}", fontsize=9)
            ax.set_xticks([])
            ax.set_yticks([])
    fig.tight_layout()
    return fig
