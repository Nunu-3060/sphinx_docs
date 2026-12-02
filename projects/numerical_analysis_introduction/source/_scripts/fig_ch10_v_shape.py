"""10 章: 各差分公式と複素ステップ微分の、刻み幅と誤差の関係（V 字型のグラフ）."""

from __future__ import annotations

import cmath
import math

import matplotlib.pyplot as plt
import numpy as np
from complex_step import complex_step
from finite_difference import backward_diff, central_diff, central_diff4, error_curve, forward_diff
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """f(x) = sin x の x = 1 での微分の誤差を刻み幅に対して描く."""
    f, x, exact = math.sin, 1.0, math.cos(1.0)
    hs = np.logspace(-16, 0, 321)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.4))
    floor = 1e-17  # 誤差が 0 の点は両対数グラフに描けないので、この値で下から抑える
    curves = [
        ("前進差分 $O(h)$", forward_diff),
        ("後退差分 $O(h)$", backward_diff),
        ("中心差分 $O(h^2)$", central_diff),
        ("4 次の中心差分 $O(h^4)$", central_diff4),
    ]
    for label, formula in curves:
        ax.loglog(hs, np.maximum(error_curve(formula, f, x, exact, hs), floor), linewidth=1.0, label=label)
    cs = np.array([abs(complex_step(cmath.sin, x, float(h)) - exact) for h in hs])
    ax.loglog(hs, np.maximum(cs, floor), linewidth=1.4, label="複素ステップ微分 $O(h^2)$")
    fig_common.loglog_slope(ax, 1e-4, 1e-6, 1.0, length=100.0)
    fig_common.loglog_slope(ax, 1e-4, 1e-11, 2.0, length=100.0)
    ax.text(1.3e-2, 2e-5, "傾き 1", fontsize=9)
    ax.text(1.3e-2, 2e-8, "傾き 2", fontsize=9)
    ax.set_xlabel(r"刻み幅 $h$")
    ax.set_ylabel("絶対誤差")
    ax.set_ylim(1e-17, 1e1)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 0.06), fontsize=8)
    return fig
