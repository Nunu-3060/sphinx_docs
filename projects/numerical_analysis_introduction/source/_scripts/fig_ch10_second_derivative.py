"""10 章: 2 階微分の中心差分の、刻み幅と誤差の関係."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from finite_difference import EPS, error_curve, optimal_steps, second_diff
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """f(x) = sin x の x = 1 での 2 階微分の誤差と見積もりを描く."""
    f, x = math.sin, 1.0
    s, c = math.sin(x), math.cos(x)
    hs = np.logspace(-9, 0, 271)
    err = error_curve(second_diff, f, x, -s, hs)
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 4.0))
    ax.loglog(hs, np.maximum(err, 1e-17), ".", markersize=3, color=fig_common.BLUE, label="実際の誤差")
    ax.loglog(hs, hs**2 / 12 * s, "--", color=fig_common.ORANGE, label=r"打ち切り誤差の項 $h^2|f^{(4)}|/12$")
    ax.loglog(hs, 4 * EPS * s / hs**2, "--", color=fig_common.GREEN,
              label=r"丸め誤差の項 $4\varepsilon_{\mathrm{mach}}|f|/h^2$")
    hopt = optimal_steps(f0=s, f2=s, f3=c, f4=s, f5=c)["2 階微分の中心差分"]
    ax.axvline(hopt, color=fig_common.GRAY, linewidth=0.8)
    ax.annotate(rf"$h^* \approx$ {hopt:.0e}", (hopt, 1e-12), xytext=(5, 0), textcoords="offset points")
    ax.set_xlabel(r"刻み幅 $h$")
    ax.set_ylabel("絶対誤差")
    ax.set_ylim(1e-13, 1e3)
    ax.legend(loc="upper center")
    return fig
