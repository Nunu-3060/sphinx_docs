"""15 章: モンテカルロ積分の誤差と信頼区間の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from mc_integration import confidence_interval, mc_integrate, rms_error_vs_n

import fig_common


def create_figure() -> Figure:
    """左: RMS 誤差と標本数、右: 95 % 信頼区間を 30 回の試行で並べたもの."""
    rng = np.random.default_rng(1503)
    exact = np.e - 1.0
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT))

    ns = [int(n) for n in np.logspace(1, 5, 9)]
    err = rms_error_vs_n(np.exp, 0.0, 1.0, exact, ns, 200, rng)
    sigma = np.sqrt((np.exp(2.0) - 1.0) / 2.0 - exact**2)
    ax1.loglog(ns, err, "o-", label="RMS 誤差（200 回の試行）")
    ax1.loglog(ns, sigma / np.sqrt(ns), "--", color=fig_common.GRAY, label=r"理論値 $\sigma/\sqrt{N}$")
    ax1.set_xlabel("標本数 $N$")
    ax1.set_ylabel("誤差")
    ax1.set_title(r"$\int_0^1 e^x\,dx$ の誤差（傾き $-1/2$）")
    ax1.legend()

    trials = 30
    for k in range(trials):
        est, se = mc_integrate(np.exp, 0.0, 1.0, 1000, rng)
        lo, hi = confidence_interval(est, se)
        color = fig_common.BLUE if lo <= exact <= hi else fig_common.RED
        ax2.plot([lo, hi], [k, k], color=color, linewidth=2.0)
        ax2.plot(est, k, "o", color=color, markersize=3)
    ax2.axvline(exact, color=fig_common.ORANGE, label="真値 $e - 1$")
    ax2.set_xlabel("推定値と 95 % 信頼区間（$N = 1000$）")
    ax2.set_ylabel("試行")
    ax2.set_title("信頼区間（赤は真値を含まない試行）")
    ax2.legend(loc="lower right")
    fig.tight_layout()
    return fig
