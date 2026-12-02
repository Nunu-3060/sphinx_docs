"""9 章: チェビシェフ多項式 T_0, ..., T_5 の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from numpy.polynomial import Chebyshev

import fig_common


def create_figure() -> Figure:
    """[-1, 1] でのチェビシェフ多項式を描く（値は -1 と 1 の間を振動する）."""
    x = np.linspace(-1.0, 1.0, 600)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 3.6))
    for k in range(6):
        ax.plot(x, Chebyshev.basis(k)(x), label=f"$T_{k}(x)$")
    ax.set_xlabel("$x$")
    ax.set_ylim(-1.15, 1.15)
    ax.legend(ncol=6, loc="upper center", bbox_to_anchor=(0.5, 1.14), fontsize=8)
    return fig
