"""11 章: 関数の評価回数と誤差で、台形則・シンプソン則・ロンバーグ積分・ガウス求積を比べる."""

from __future__ import annotations

import math
from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from gauss_legendre import gauss_legendre
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from newton_cotes import simpson, trapezoid
from romberg import romberg

import fig_common

Array = npt.NDArray[np.float64]


def runge(x: Array) -> Array:
    """1 / (1 + 25 x^2)."""
    return 1.0 / (1.0 + 25.0 * x**2)


def plot_case(ax: Axes, f: Callable[[Array], Array], a: float, b: float, exact: float, title: str) -> None:
    """1 つの積分について、各手法の評価回数と誤差を描く."""
    floor = 1e-17
    ns = 2 ** np.arange(1, 12)
    ax.loglog(ns + 1, [max(abs(trapezoid(f, a, b, int(n)) - exact), floor) for n in ns], "o-", markersize=3,
              label="複合台形則")
    ax.loglog(ns + 1, [max(abs(simpson(f, a, b, int(n)) - exact), floor) for n in ns], "s-", markersize=3,
              label="複合シンプソン則")
    evals, errs = [], []
    for levels in range(1, 12):
        table, count = romberg(f, a, b, levels)
        evals.append(count)
        errs.append(max(abs(table[-1, -1] - exact), floor))
    ax.loglog(evals, errs, "^-", markersize=3, label="ロンバーグ積分")
    gn = np.arange(2, 81, 3)
    ax.loglog(gn, [max(abs(gauss_legendre(f, a, b, int(n)) - exact), floor) for n in gn], "D-", markersize=3,
              label="ガウス・ルジャンドル")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("関数の評価回数")
    ax.set_ylim(1e-17, 1)


def create_figure() -> Figure:
    """滑らかな関数とルンゲ関数の 2 つの例を並べて描く."""
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.0), sharey=True)
    plot_case(axes[0], np.exp, 0.0, 1.0, math.e - 1.0, r"$\int_0^1 e^x\,dx$")
    plot_case(axes[1], runge, -1.0, 1.0, 0.4 * math.atan(5.0), r"$\int_{-1}^{1} \frac{dx}{1+25x^2}$")
    axes[0].set_ylabel("絶対誤差")
    axes[0].legend(loc="lower left", fontsize=8)
    return fig
