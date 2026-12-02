"""4 章: ニュートン法で接線と x 軸の交点を次の近似値にする様子の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from newton import newton

import fig_common


def create_figure() -> Figure:
    """f(x) = x^2 - 2 に対するニュートン法（x0 = 3）の最初の 3 本の接線を描く."""
    _, history = newton(lambda x: x * x - 2.0, lambda x: 2.0 * x, 3.0)
    fig, ax = plt.subplots()
    x = np.linspace(0.8, 3.2, 200)
    ax.plot(x, x**2 - 2.0, color=fig_common.BLUE, label=r"$f(x) = x^2 - 2$")
    ax.axhline(0.0, color="black", linewidth=0.8)
    for k in range(3):
        xk = history[k]
        fk = xk * xk - 2.0
        # 点 (x_k, f(x_k)) での接線を、次の近似値 x_{k+1} の少し先まで描く
        t = np.linspace(history[k + 1] - 0.15, xk + 0.1, 50)
        ax.plot(t, fk + 2.0 * xk * (t - xk), color=fig_common.ORANGE, linewidth=1.0, label="接線" if k == 0 else None)
        ax.plot([xk, xk], [0.0, fk], color=fig_common.GRAY, linestyle=":", linewidth=1.0)
        ax.plot([xk], [fk], "o", color=fig_common.ORANGE)
        ax.annotate(f"$x_{k}$", (xk, 0.0), textcoords="offset points", xytext=(0, -15), ha="center")
    ax.plot([np.sqrt(2.0)], [0.0], "o", color=fig_common.RED, label=r"解 $\sqrt{2}$")
    ax.set_xlabel(r"$x$")
    ax.set_ylabel(r"$f(x)$")
    ax.set_ylim(-2.5, 8.0)
    ax.legend(loc="upper left")
    return fig
