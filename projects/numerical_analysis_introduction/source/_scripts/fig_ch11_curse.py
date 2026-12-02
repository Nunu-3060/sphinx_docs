"""11 章: 次元の呪い（テンソル積の台形則の評価回数と誤差）."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from multiple_integrals import gaussian, gaussian_exact, integrate_nd, trapezoid_1d

import fig_common


def create_figure() -> Figure:
    """次元 d = 1, 2, 3, 4 で、評価回数 N に対する相対誤差を描く."""
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.2))
    max_points = 1_000_000
    for d in (1, 2, 3, 4):
        exact = gaussian_exact(d)
        n_max = int(round(max_points ** (1.0 / d)))
        ns = np.unique(np.geomspace(3, n_max, 12).astype(int))
        evals, errs = [], []
        for n in ns:
            x1, w1 = trapezoid_1d(int(n))
            value, count = integrate_nd(gaussian, x1, w1, d)
            evals.append(count)
            errs.append(abs(value - exact) / exact)
        ax.loglog(evals, errs, "o-", markersize=3, label=f"d = {d}（傾き −2/{d}）")
    ax.set_xlabel(r"関数の評価回数 $N = n^d$")
    ax.set_ylabel("相対誤差")
    ax.legend(loc="lower left")
    return fig
