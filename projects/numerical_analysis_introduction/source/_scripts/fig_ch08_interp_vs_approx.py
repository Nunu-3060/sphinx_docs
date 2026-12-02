"""8 章: 補間と近似（最小二乗法）の違いの図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from lagrange import barycentric_eval, barycentric_weights


def create_figure() -> Figure:
    """雑音のあるデータに対する補間多項式と最小二乗の直線・2 次式を比べる."""
    rng = np.random.default_rng(3)
    xn = np.linspace(0.0, 1.0, 9)
    yn = 0.5 + 0.8 * xn + 0.08 * rng.standard_normal(xn.size)
    x = np.linspace(0.0, 1.0, 400)
    p_interp = barycentric_eval(xn, yn, barycentric_weights(xn), x)
    c2 = np.polyfit(xn, yn, 2)

    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 3.6))
    ax.plot(x, p_interp, color=fig_common.BLUE, label="補間（8 次多項式、全点を通る）")
    ax.plot(x, np.polyval(c2, x), color=fig_common.ORANGE, label="近似（最小二乗法の 2 次式）")
    ax.plot(x, 0.5 + 0.8 * x, color=fig_common.GRAY, linestyle=":", label="データを作った直線")
    ax.plot(xn, yn, "o", color="black", markersize=5, label="データ")
    ax.set_xlabel("$x$")
    ax.set_ylabel("$y$")
    ax.legend(loc="upper left")
    return fig
