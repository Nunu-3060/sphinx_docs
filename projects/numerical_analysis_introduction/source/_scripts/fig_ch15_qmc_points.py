"""15 章: 一様乱数・ソボル列・ハルトン列の点の配置の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from mc_quasi import points

import fig_common

FORMAT = "png"


def create_figure() -> Figure:
    """2 次元の単位正方形に 256 点を置いた様子を 3 種類並べる."""
    rng = np.random.default_rng(7)
    fig, axes = plt.subplots(1, 3, figsize=(fig_common.WIDTH * 1.5, fig_common.HEIGHT * 0.95))
    for ax, (kind, title) in zip(axes, [("mc", "一様乱数"), ("sobol", "ソボル列"), ("halton", "ハルトン列")]):
        p = points(kind, 256, 2, rng)
        ax.scatter(p[:, 0], p[:, 1], s=5, color=fig_common.BLUE)
        ax.set_xlim(0.0, 1.0)
        ax.set_ylim(0.0, 1.0)
        ax.set_aspect("equal")
        ax.set_xticks([0.0, 0.5, 1.0])
        ax.set_yticks([0.0, 0.5, 1.0])
        ax.grid(False)
        ax.set_title(f"{title}（256 点）")
    fig.tight_layout()
    return fig
