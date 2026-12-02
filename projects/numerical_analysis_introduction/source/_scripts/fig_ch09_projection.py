"""9 章: 最小二乗解を直交射影として表す図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """A の列空間（平面）、b、その射影 A c、残差 r = b - A c を 3 次元で描く."""
    a1 = np.array([1.0, 0.0, 0.0])
    a2 = np.array([0.3, 1.0, 0.0])
    b = np.array([0.9, 0.7, 0.8])
    A = np.column_stack([a1, a2])
    c = np.linalg.lstsq(A, b, rcond=None)[0]
    p = A @ c
    fig = plt.figure(figsize=(fig_common.WIDTH, 4.2))
    ax = fig.add_subplot(projection="3d")
    s, t = np.meshgrid(np.linspace(-0.2, 1.3, 2), np.linspace(-0.2, 1.1, 2))
    ax.plot_surface(s * a1[0] + t * a2[0], s * a1[1] + t * a2[1], np.zeros_like(s), alpha=0.15,
                    color=fig_common.BLUE)
    arrows = [(a1, fig_common.GRAY, r"$\mathbf{a}_1$"), (a2, fig_common.GRAY, r"$\mathbf{a}_2$"),
              (b, "black", r"$\mathbf{b}$"), (p, fig_common.BLUE, r"$A\mathbf{c}$")]
    for v, color, label in arrows:
        ax.quiver(0.0, 0.0, 0.0, v[0], v[1], v[2], color=color, arrow_length_ratio=0.08, linewidth=1.5)
        ax.text(1.08 * v[0], 1.08 * v[1], 1.08 * v[2], label, fontsize=12)
    d = b - p
    ax.quiver(p[0], p[1], p[2], d[0], d[1], d[2], color=fig_common.ORANGE, arrow_length_ratio=0.1, linewidth=1.5)
    m = p + 0.5 * d
    ax.text(m[0] + 0.05, m[1], m[2], r"$\mathbf{r} = \mathbf{b} - A\mathbf{c}$", fontsize=11, color=fig_common.ORANGE)
    ax.set_xlim(0, 1.2)
    ax.set_ylim(0, 1.2)
    ax.set_zlim(0, 1.0)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_zticks([])
    ax.view_init(elev=22, azim=-60)
    return fig
