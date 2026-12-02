"""10 章: 前進差分・中心差分の割線と接線の図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from finite_difference import central_diff, forward_diff
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """f(x) = sin x の接線と、前進差分・中心差分に対応する割線を描く."""
    f = math.sin
    x0, h = 0.9, 0.6
    xs = np.linspace(0.0, 2.0, 200)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.2))
    ax.plot(xs, np.sin(xs), color="black", linewidth=1.8, label=r"$f(x) = \sin x$")
    slope_t = math.cos(x0)
    slope_f = forward_diff(f, x0, h)
    slope_c = central_diff(f, x0, h)
    ax.plot(xs, f(x0) + slope_t * (xs - x0), color=fig_common.GRAY, linewidth=1.3,
            label=f"接線（傾き {slope_t:.3f}）")
    ax.plot(xs, f(x0) + slope_f * (xs - x0), color=fig_common.ORANGE, linestyle="--", linewidth=1.3,
            label=f"前進差分の割線（傾き {slope_f:.3f}）")
    # 中心差分の割線は x0 - h と x0 + h を結ぶ（x0 を通るように平行移動したものも描く）
    ax.plot([x0 - h, x0 + h], [f(x0 - h), f(x0 + h)], color=fig_common.BLUE, linewidth=1.3,
            label=f"中心差分の割線（傾き {slope_c:.3f}）")
    ax.plot(xs, f(x0) + slope_c * (xs - x0), color=fig_common.BLUE, linestyle=":", linewidth=1.0,
            label="中心差分の割線を平行移動したもの")
    for px in (x0 - h, x0, x0 + h):
        ax.plot(px, f(px), "o", color="black", markersize=5)
    ax.set_xticks([x0 - h, x0, x0 + h], [r"$x-h$", r"$x$", r"$x+h$"])
    ax.set_xlim(0.0, 2.0)
    ax.set_ylim(0.0, 1.5)
    ax.set_ylabel(r"$y$")
    ax.legend(loc="lower right", fontsize=8)
    return fig
