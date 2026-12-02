"""8 章: 3 次スプラインの境界条件による誤差の分布の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from cubic_spline import Boundary, spline_eval, spline_moments, test_function, test_slopes


def create_figure() -> Figure:
    """区間数 16 のスプラインの誤差 |S(x) - f(x)| を境界条件ごとに描く（片対数）."""
    a, b = 0.0, 2.0
    n = 16
    xn = np.linspace(a, b, n + 1)
    yn = test_function(xn)
    x = np.linspace(a, b, 4001)
    f = test_function(x)
    slopes = test_slopes(a, b)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 3.6))
    cases: list[tuple[str, Boundary]] = [("自然", "natural"), ("not-a-knot", "not-a-knot"), ("clamped", "clamped")]
    for (label, bc), color in zip(cases, [fig_common.BLUE, fig_common.ORANGE, fig_common.GREEN]):
        err = np.abs(spline_eval(xn, yn, spline_moments(xn, yn, bc, slopes), x) - f)
        ax.semilogy(x, err + 1e-16, color=color, linewidth=1.0, label=label)
    ax.set_ylim(1e-8, 1e-1)
    ax.set_xlabel("$x$")
    ax.set_ylabel(r"$|S(x) - f(x)|$")
    ax.legend(loc="upper center", ncol=3)
    return fig
