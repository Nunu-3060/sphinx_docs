"""12 章: 陽解法と陰解法の安定領域の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from ode_stability import amplification_functions

import fig_common


def _draw_regions(ax: Axes, names: list[tuple[str, str]], X: np.ndarray, Y: np.ndarray) -> None:
    """|R(z)| <= 1 の領域を薄く塗り、境界 |R(z)| = 1 を線で描く."""
    amps = amplification_functions()
    Z = (X + 1j * Y).astype(np.complex128)
    handles = []
    for name, color in names:
        A = amps[name](Z)
        ax.contourf(X, Y, A, levels=[0.0, 1.0], colors=[color], alpha=0.12)
        ax.contour(X, Y, A, levels=[1.0], colors=[color], linewidths=1.6)
        handles.append(Line2D([], [], color=color, label=name))
    ax.legend(handles=handles, loc="upper left", fontsize=8)
    ax.axhline(0.0, color="k", linewidth=0.6)
    ax.axvline(0.0, color="k", linewidth=0.6)
    ax.set_xlabel(r"Re $z$（$z = h\lambda$）")
    ax.set_ylabel(r"Im $z$")
    ax.set_aspect("equal")


def create_figure() -> Figure:
    """複素平面上の安定領域（左: 陽解法、右: 陰解法）を描く."""
    x = np.linspace(-4.0, 2.0, 481)
    y = np.linspace(-3.5, 3.5, 561)
    X, Y = np.meshgrid(x, y)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.6))
    explicit = [("オイラー法", fig_common.BLUE), ("ホイン法（RK2）", fig_common.ORANGE),
                ("RK4", fig_common.GREEN), ("AB2", fig_common.RED)]
    _draw_regions(ax1, explicit, X, Y)
    ax1.set_title("陽解法（境界の内側が安定）", fontsize=10)
    implicit = [("後退オイラー法", fig_common.PURPLE), ("台形則", fig_common.BROWN)]
    _draw_regions(ax2, implicit, X, Y)
    ax2.set_title("陰解法（後退オイラー法は円の外側、台形則は左半平面）", fontsize=10)
    fig.tight_layout()
    return fig
