"""8 章: 散布データの 2 次元補間（griddata と RBFInterpolator）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from scipy.interpolate import RBFInterpolator, griddata

import fig_common
from interp_multidim import surface

FORMAT = "png"


def create_figure() -> Figure:
    """真の関数と、100 点の散布データからの 3 種類の補間を並べて描く."""
    rng = np.random.default_rng(0)
    pts = rng.uniform(-1.0, 1.0, size=(100, 2))
    vals = surface(pts[:, 0], pts[:, 1])
    g = np.linspace(-1.0, 1.0, 161)
    X, Y = np.meshgrid(g, g)
    q = np.column_stack([X.ravel(), Y.ravel()])
    panels = [
        ("真の関数", surface(X, Y)),
        ("griddata（linear）", griddata(pts, vals, q, method="linear").reshape(X.shape)),
        ("griddata（cubic）", griddata(pts, vals, q, method="cubic").reshape(X.shape)),
        ("RBFInterpolator（TPS）", RBFInterpolator(pts, vals, kernel="thin_plate_spline")(q).reshape(X.shape)),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(fig_common.WIDTH * 1.6, 2.9), sharey=True)
    for ax, (title, Z) in zip(axes, panels):
        im = ax.pcolormesh(X, Y, Z, cmap="viridis", vmin=-1.5, vmax=1.5, shading="auto")
        ax.plot(pts[:, 0], pts[:, 1], ".", color="white", markersize=2.5)
        ax.set_title(title, fontsize=10)
        ax.set_aspect("equal")
        ax.set_xlabel("$x$")
        ax.grid(False)
    axes[0].set_ylabel("$y$")
    fig.colorbar(im, ax=axes, shrink=0.8)
    return fig
