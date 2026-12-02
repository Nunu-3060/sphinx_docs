"""2 章: 桁落ちによる相対誤差の増大（2 次方程式の解、e^x - 1）の図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from cancellation import quadratic_roots_naive, quadratic_roots_stable, relative_error, small_root_reference
from matplotlib.figure import Figure

import fig_common

FLOOR = 1e-17  # 誤差 0 を両対数グラフに描くための下限


def create_figure() -> Figure:
    """左に 2 次方程式の小さい解、右に e^x - 1 の相対誤差を描く."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, fig_common.HEIGHT))
    bs = np.geomspace(1e1, 1e9, 60)
    naive = []
    stable = []
    for b in bs:
        ref = small_root_reference(float(b))
        naive.append(max(relative_error(quadratic_roots_naive(1.0, float(b), 1.0)[0], ref), FLOOR))
        stable.append(max(relative_error(quadratic_roots_stable(1.0, float(b), 1.0)[1], ref), FLOOR))
    ax1.loglog(bs, naive, "o", markersize=3, label="解の公式そのまま")
    ax1.loglog(bs, stable, "s", markersize=3, label="変形した式")
    ax1.loglog(bs, 1.1e-16 * bs**2, "--", color=fig_common.GRAY, linewidth=1.0, label=r"$u\, b^2$")
    ax1.set_ylim(FLOOR / 2, 10)
    ax1.set_xlabel("b")
    ax1.set_ylabel("相対誤差")
    ax1.set_title(r"$x^2 + bx + 1 = 0$ の小さい解")
    ax1.legend()

    xs = np.geomspace(1e-16, 1e-1, 60)
    err = [max(relative_error(math.exp(float(x)) - 1.0, math.expm1(float(x))), FLOOR) for x in xs]
    ax2.loglog(xs, err, "o", markersize=3, label="exp(x) - 1")
    ax2.loglog(xs, 1.1e-16 / xs, "--", color=fig_common.GRAY, linewidth=1.0, label=r"$u / x$")
    ax2.set_ylim(FLOOR / 2, 10)
    ax2.set_xlabel("x")
    ax2.set_ylabel("相対誤差（expm1 との比較）")
    ax2.set_title(r"$e^x - 1$")
    ax2.legend()
    fig.tight_layout()
    return fig
