"""8 章: 段差のあるデータでの 3 次スプラインと PCHIP の比較の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from interp_scipy_tools import interpolants, step_data


def create_figure() -> Figure:
    """CubicSpline・Akima・PCHIP の補間曲線を描く."""
    xn, yn = step_data()
    x = np.linspace(xn[0], xn[-1], 2001)
    curves = interpolants(xn, yn)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 3.6))
    for name, color in [("CubicSpline", fig_common.BLUE), ("Akima1DInterpolator", fig_common.GREEN),
                        ("PchipInterpolator", fig_common.ORANGE)]:
        ax.plot(x, curves[name], color=color, label=name)
    ax.plot(xn, yn, "o", color="black", markersize=5, label="データ")
    ax.set_xlabel("$x$")
    ax.set_ylabel("$y$")
    ax.legend(loc="upper left")
    return fig
