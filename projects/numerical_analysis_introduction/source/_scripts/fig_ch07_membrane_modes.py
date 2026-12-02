"""7 章: 長方形の膜の低い固有モード（eigsh で求めた固有ベクトル）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from sparse_eigsh import lowest_modes, rectangle_laplacian

import fig_common

FORMAT = "png"


def create_figure() -> Figure:
    """長方形 (0, 1) x (0, 2/3) の膜の固有値の小さい 6 つのモードを描く."""
    h = 1.0 / 60
    nx, ny = 59, 39
    lam, V = lowest_modes(rectangle_laplacian(nx, ny, h), 6)
    fig, axes = plt.subplots(2, 3, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT * 1.3))
    for i, ax in enumerate(axes.ravel()):
        u = V[:, i].reshape(ny, nx)  # 行が y 方向、列が x 方向
        u = u / np.max(np.abs(u))
        if u.ravel()[np.argmax(np.abs(u))] < 0:
            u = -u  # 固有ベクトルの符号は任意なので、最大振幅の点を正にそろえる
        ax.imshow(u, origin="lower", extent=(0, 1, 0, 2 / 3), cmap="RdBu_r", vmin=-1, vmax=1)
        ax.set_title(rf"$\lambda_{i + 1} = {lam[i]:.2f}$", fontsize=10)
        ax.set_xticks([0, 0.5, 1])
        ax.set_yticks([0, 1 / 3, 2 / 3], ["0", "1/3", "2/3"])
        ax.grid(False)
    fig.suptitle("長方形の膜の固有モード（赤と青は変位の符号、白は節）", fontsize=11)
    fig.tight_layout()
    return fig
