"""11 章: 台形則・シンプソン則・複合台形則が近似する面積の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.figure import Figure

import fig_common

Array = npt.NDArray[np.float64]


def f(x: Array) -> Array:
    """図に使う関数."""
    return np.asarray(1.0 + 0.6 * np.sin(2.2 * x) + 0.25 * x, dtype=np.float64)


def create_figure() -> Figure:
    """被積分関数と、各公式が積分する補間多項式を描く."""
    a, b = 0.0, 2.0
    xs = np.linspace(a, b, 300)
    fig, axes = plt.subplots(1, 3, figsize=(fig_common.WIDTH * 1.5, 3.2), sharey=True)

    # 台形則: 両端を結ぶ直線
    ax = axes[0]
    ax.fill_between([a, b], [f(np.array([a]))[0], f(np.array([b]))[0]], color=fig_common.ORANGE, alpha=0.3)
    ax.plot([a, b], f(np.array([a, b])), "o-", color=fig_common.ORANGE)
    ax.set_title("台形則（1 次式で近似）")

    # シンプソン則: 両端と中点を通る放物線
    ax = axes[1]
    nodes = np.array([a, 0.5 * (a + b), b])
    coef = np.polyfit(nodes, f(nodes), 2)
    ax.fill_between(xs, np.polyval(coef, xs), color=fig_common.GREEN, alpha=0.3)
    ax.plot(xs, np.polyval(coef, xs), color=fig_common.GREEN)
    ax.plot(nodes, f(nodes), "o", color=fig_common.GREEN)
    ax.set_title("シンプソン則（2 次式で近似）")

    # 複合台形則: 小区間ごとの台形
    ax = axes[2]
    nodes = np.linspace(a, b, 5)
    ax.fill_between(nodes, f(nodes), color=fig_common.BLUE, alpha=0.3)
    ax.plot(nodes, f(nodes), "o-", color=fig_common.BLUE)
    for v in nodes:
        ax.plot([v, v], [0.0, f(np.array([v]))[0]], color=fig_common.BLUE, linewidth=0.8)
    ax.set_title("複合台形則（n = 4）")

    for ax in axes:
        ax.plot(xs, f(xs), color="black", linewidth=1.5)
        ax.set_xlim(a - 0.1, b + 0.1)
        ax.set_ylim(0.0, 2.2)
        ax.set_xlabel(r"$x$")
    axes[0].set_ylabel(r"$f(x)$")
    return fig
