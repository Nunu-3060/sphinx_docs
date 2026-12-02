"""15 章: 準モンテカルロ法とモンテカルロ法の誤差の比較の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from mc_quasi import rms_errors

import fig_common


def create_figure() -> Figure:
    """5 次元の積分の RMS 誤差を点数に対して両対数で描く."""
    d = 5
    ms = list(range(6, 17))
    ns = 2.0 ** np.array(ms)
    fig, ax = plt.subplots()
    for kind, label, marker in [("mc", "モンテカルロ（一様乱数）", "o"), ("sobol", "ソボル列", "s"),
                                ("halton", "ハルトン列", "^")]:
        ax.loglog(ns, rms_errors(kind, d, ms, 20, seed=15), marker + "-", label=label)
    fig_common.loglog_slope(ax, 1e2, 4e-1, -0.5, length=300.0, label=r"傾き $-1/2$")
    ax.loglog([1e2, 3e4], [3e-2, 3e-2 / 300.0], ":", color=fig_common.GRAY, label="傾き $-1$")
    ax.set_xlabel("点数 $N$")
    ax.set_ylabel("RMS 誤差（20 回の試行）")
    ax.set_title(r"5 次元の積分 $\int_{[0,1]^5} \prod_i (\pi/2)\sin(\pi x_i)\,dx$")
    ax.legend()
    return fig
