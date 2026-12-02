"""11 章: 周期関数に対する台形則の指数関数的な収束（片対数グラフ）."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from periodic_trapezoid import exp_cos, make_rational, periodic_trapezoid, trapezoid
from scipy.special import i0

import fig_common


def create_figure() -> Figure:
    """周期関数の 1 周期の積分と、周期的でない関数の積分で台形則の誤差を比べる."""
    two_pi = 2.0 * math.pi
    ns = np.arange(2, 81, 2)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.2))
    cases = [
        (r"$e^{\cos x}$", exp_cos, two_pi * float(i0(1.0))),
        (r"$1/(2+\cos x)$", make_rational(2.0), two_pi / math.sqrt(3.0)),
        (r"$1/(1.1+\cos x)$", make_rational(1.1), two_pi / math.sqrt(1.1**2 - 1.0)),
    ]
    for label, f, exact in cases:
        err = [abs(periodic_trapezoid(f, two_pi, int(n)) - exact) for n in ns]
        ax.semilogy(ns, np.maximum(err, 1e-17), "o-", markersize=3, label=label + "（周期関数、[0, 2π]）")
    err_np = [abs(trapezoid(np.exp, 0.0, 1.0, int(n)) - (math.e - 1.0)) for n in ns]
    ax.semilogy(ns, err_np, "s-", markersize=3, color=fig_common.GRAY, label=r"$e^{x}$（周期的でない、[0, 1]）")
    ax.set_xlabel(r"点の数 $n$")
    ax.set_ylabel("絶対誤差")
    ax.set_ylim(1e-17, 10)
    ax.legend(loc="upper right", fontsize=8)
    return fig
