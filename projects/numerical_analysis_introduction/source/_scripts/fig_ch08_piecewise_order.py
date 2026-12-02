"""8 章: 区分的な補間とスプラインの誤差の次数（両対数）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

import fig_common
from cubic_spline import Boundary, spline_eval, spline_moments, test_slopes
from piecewise_hermite import hermite_cubic, piecewise_linear, test_derivative, test_function


def create_figure() -> Figure:
    """区間数を変えたときの最大誤差を手法ごとに描く."""
    a, b = 0.0, 2.0
    x = np.linspace(a, b, 20001)
    f = test_function(x)
    slopes = test_slopes(a, b)
    ns = np.array([8, 16, 32, 64, 128, 256, 512])
    h = (b - a) / ns
    labels = ["区分線形", "スプライン（自然）", "スプライン（not-a-knot）", "スプライン（clamped）", "エルミート"]
    errs: dict[str, list[float]] = {k: [] for k in labels}
    cases: list[tuple[str, Boundary]] = [
        ("スプライン（自然）", "natural"), ("スプライン（not-a-knot）", "not-a-knot"), ("スプライン（clamped）", "clamped")
    ]
    for n in ns:
        xn = np.linspace(a, b, n + 1)
        yn = test_function(xn)
        errs["区分線形"].append(float(np.max(np.abs(piecewise_linear(xn, yn, x) - f))))
        errs["エルミート"].append(float(np.max(np.abs(hermite_cubic(xn, yn, test_derivative(xn), x) - f))))
        for key, bc in cases:
            M = spline_moments(xn, yn, bc, slopes)
            errs[key].append(float(np.max(np.abs(spline_eval(xn, yn, M, x) - f))))
    fig, ax = plt.subplots()
    markers = ["o", "^", "s", "D", "v"]
    for (label, e), marker in zip(errs.items(), markers):
        ax.loglog(h, e, marker=marker, markersize=4, label=label)
    fig_common.loglog_slope(ax, 0.01, 2e-3, 2.0, length=10.0, label="傾き 2")
    fig_common.loglog_slope(ax, 0.01, 1e-9, 4.0, length=10.0, label="傾き 4")
    ax.set_xlabel("刻み幅 $h$")
    ax.set_ylabel("最大誤差")
    ax.legend(fontsize=8)
    return fig
