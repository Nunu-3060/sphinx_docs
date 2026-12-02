"""15 章: ローゼンブロック関数の等高線と最適化手法の軌跡の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from opt_gradient_descent import gradient_descent
from opt_newton_bfgs import bfgs, newton_minimize
from opt_rosenbrock import X0, rosenbrock, rosenbrock_grad, rosenbrock_hess

import fig_common


def create_figure() -> Figure:
    """勾配降下法・ニュートン法・BFGS 法の軌跡を等高線の上に描く."""
    xs = np.linspace(-1.6, 1.6, 300)
    ys = np.linspace(-0.6, 1.8, 300)
    X, Y = np.meshgrid(xs, ys)
    Z = (1.0 - X) ** 2 + 100.0 * (Y - X**2) ** 2
    levels = np.logspace(-1.5, 3.0, 16)

    runs = [
        ("勾配降下法", gradient_descent(rosenbrock, rosenbrock_grad, X0)[1], fig_common.RED),
        ("ニュートン法", newton_minimize(rosenbrock, rosenbrock_grad, rosenbrock_hess, X0)[1], fig_common.BLUE),
        ("BFGS 法", bfgs(rosenbrock, rosenbrock_grad, X0)[1], fig_common.GREEN),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(fig_common.WIDTH * 1.6, fig_common.HEIGHT * 0.95), sharey=True)
    for ax, (name, path, color) in zip(axes, runs):
        ax.contour(X, Y, Z, levels=levels, colors=fig_common.GRAY, linewidths=0.5)
        marker = "" if len(path) > 200 else "o"
        ax.plot(path[:, 0], path[:, 1], marker + "-", color=color, markersize=3, linewidth=1.0)
        ax.plot(X0[0], X0[1], "ks", markersize=5)
        ax.plot(1.0, 1.0, "k*", markersize=10)
        ax.set_title(f"{name}（{len(path) - 1} 反復）")
        ax.set_xlabel("$x$")
        ax.grid(False)
    axes[0].set_ylabel("$y$")
    fig.tight_layout()
    return fig
