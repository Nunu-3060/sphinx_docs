"""7 章: シフトなし QR 法で行列が対角行列に近づく様子の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LogNorm
from matplotlib.figure import Figure
from qr_algorithm import hessenberg_reduction, qr_unshifted, test_matrix

import fig_common

FORMAT = "png"


def create_figure() -> Figure:
    """元の行列・三重対角化後・QR 法 10 回後・50 回後の成分の絶対値を色で示す."""
    A = test_matrix()
    H, _ = hessenberg_reduction(A)
    mats = [("元の行列 A", A), ("三重対角化後 H", H)]
    for k in (10, 50):
        Ak, _ = qr_unshifted(H, k)
        mats.append((f"QR 法 {k} 回後", Ak))
    fig, axes = plt.subplots(1, 4, figsize=(fig_common.WIDTH * 1.6, fig_common.HEIGHT * 0.75))
    norm = LogNorm(vmin=1e-6, vmax=10)
    im = None
    for ax, (title, M) in zip(axes, mats):
        im = ax.imshow(np.maximum(np.abs(M), 1e-6), cmap="viridis", norm=norm)
        ax.set_title(title, fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.grid(False)
    assert im is not None
    fig.colorbar(im, ax=axes, shrink=0.8, label="成分の絶対値（1e-6 未満は 1e-6）")
    return fig
