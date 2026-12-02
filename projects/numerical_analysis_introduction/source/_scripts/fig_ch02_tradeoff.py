"""2 章: 前進差分の誤差に見る打ち切り誤差と丸め誤差の兼ね合いの図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from truncation_rounding import forward_difference  # examples/ch02_floating_point/truncation_rounding.py

import fig_common


def create_figure() -> Figure:
    """刻み幅 h と前進差分の誤差の関係を両対数で描く."""
    u = float(np.finfo(float).eps) / 2
    x = 1.0
    hs = np.geomspace(1e-16, 1e-1, 120)
    err = [max(abs(forward_difference(math.sin, x, float(h)) - math.cos(x)), 1e-17) for h in hs]
    fig, ax = plt.subplots()
    ax.loglog(hs, err, "o", markersize=3, color=fig_common.BLUE, label="前進差分の誤差")
    ax.loglog(hs, math.sin(x) * hs / 2, "--", color=fig_common.ORANGE, label=r"打ち切り誤差 $|f''(x)|\, h / 2$")
    ax.loglog(hs, 2 * u * math.sin(x) / hs, "--", color=fig_common.GREEN, label=r"丸め誤差の上限の目安 $2u|f(x)| / h$")
    ax.set_ylim(1e-11, 10)
    ax.set_xlabel("刻み幅 h")
    ax.set_ylabel("誤差")
    ax.set_title(r"$f(x) = \sin x$ の $x = 1$ での微分を前進差分で近似")
    ax.legend(loc="upper center")
    return fig
