"""10 章: 打ち切り誤差と丸め誤差の和としての差分の誤差（前進差分・中心差分）の図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from finite_difference import EPS, central_diff, error_curve, forward_diff, optimal_steps
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """f(x) = sin x の x = 1 での誤差の実測値と、誤差の見積もりの各項を描く."""
    f, x = math.sin, 1.0
    s, c = math.sin(x), math.cos(x)
    hs = np.logspace(-16, 0, 400)
    h_opt = optimal_steps(f0=s, f2=s, f3=c, f4=s, f5=c)
    cases = [
        ("前進差分", forward_diff, hs / 2 * s, 2 * EPS * s / hs, h_opt["前進差分"]),
        ("中心差分", central_diff, hs**2 / 6 * c, EPS * s / hs, h_opt["中心差分"]),
    ]
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.0), sharey=True)
    for ax, (name, formula, trunc, rnd, hopt) in zip(axes, cases):
        err = error_curve(formula, f, x, c, hs)
        ax.loglog(hs, np.maximum(err, 1e-17), ".", color=fig_common.BLUE, markersize=2.5, label="実際の誤差")
        ax.loglog(hs, trunc, "--", color=fig_common.ORANGE, label="打ち切り誤差の項")
        ax.loglog(hs, rnd, "--", color=fig_common.GREEN, label="丸め誤差の項")
        ax.loglog(hs, trunc + rnd, "-", color=fig_common.RED, linewidth=1.0, label="見積もり（2 つの項の和）")
        ax.axvline(hopt, color=fig_common.GRAY, linewidth=0.8)
        ax.annotate(rf"$h^* \approx$ {hopt:.0e}", (hopt, 1e-14), xytext=(5, 0), textcoords="offset points",
                    fontsize=9)
        ax.set_title(name)
        ax.set_xlabel(r"刻み幅 $h$")
        ax.set_ylim(1e-16, 1e2)
        ax.set_xlim(1e-16, 1)
    axes[0].set_ylabel("絶対誤差")
    axes[0].legend(loc="upper center", fontsize=8)
    return fig
