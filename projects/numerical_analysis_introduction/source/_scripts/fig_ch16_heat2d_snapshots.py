"""16 章: 2 次元熱伝導の温度分布の時間変化の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from heat_2d import plate_initial, steady_state, theta_stepper
from matplotlib.figure import Figure

import fig_common

FORMAT = "png"


def create_figure() -> Figure:
    """上の辺を温度 1 に保った板の温度分布を 4 つの時刻で並べる."""
    n = 63
    dt = 0.001
    U = plate_initial(n)
    step = theta_stepper(n, dt, 1.0)
    snaps: dict[str, np.ndarray] = {}
    for k in range(1, 201):
        U = step(U)
        if k in (10, 50, 200):
            snaps[f"$t = {k * dt:.2f}$"] = U.copy()
    snaps["定常解"] = steady_state(plate_initial(n))

    fig, axes = plt.subplots(1, 4, figsize=(fig_common.WIDTH * 1.8, fig_common.HEIGHT * 0.75), layout="constrained")
    im = None
    for ax, (title, V) in zip(axes, snaps.items()):
        im = ax.imshow(V, origin="lower", extent=(0.0, 1.0, 0.0, 1.0), cmap="inferno", vmin=0.0, vmax=1.0)
        ax.contour(np.linspace(0, 1, n + 2), np.linspace(0, 1, n + 2), V, levels=[0.1, 0.25, 0.5],
                   colors="white", linewidths=0.6)
        ax.set_title(title)
        ax.set_xticks([0.0, 0.5, 1.0])
        ax.set_yticks([0.0, 0.5, 1.0])
        ax.grid(False)
    assert im is not None
    fig.colorbar(im, ax=list(axes), shrink=0.8, label="温度 $u$")
    return fig
