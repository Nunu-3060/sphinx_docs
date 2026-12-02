"""1 章: 減衰の方程式のオイラー法による数値解と厳密解の比較の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from first_simulation import euler_decay, exact_solution  # examples/ch01_introduction/first_simulation.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """左に解の比較、右に刻み幅と誤差の関係（両対数）を描く."""
    y0, k, t_end = 1.0, 1.0, 2.0
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, fig_common.HEIGHT))
    t_fine = np.linspace(0.0, t_end, 200)
    ax1.plot(t_fine, exact_solution(t_fine, y0, k), color="black", label="厳密解")
    for n, marker in [(4, "o"), (8, "s"), (16, "^")]:
        t, y = euler_decay(y0, k, t_end, n)
        ax1.plot(t, y, marker=marker, markersize=4, label=f"オイラー法 (h = {t_end / n:g})")
    ax1.set_xlabel("時刻 t")
    ax1.set_ylabel("y(t)")
    ax1.set_title("数値解と厳密解")
    ax1.legend()

    ns = 2 ** np.arange(2, 13)
    hs = t_end / ns
    exact_end = float(exact_solution(np.array([t_end]), y0, k)[0])
    errors = [abs(float(euler_decay(y0, k, t_end, int(n))[1][-1]) - exact_end) for n in ns]
    ax2.loglog(hs, errors, "o-", color=fig_common.BLUE, label="t = 2 での誤差")
    fig_common.loglog_slope(ax2, float(hs[-1]), errors[-1] * 0.4, 1.0, length=100.0, label="傾き 1 の目安線")
    ax2.set_xlabel("刻み幅 h")
    ax2.set_ylabel("誤差")
    ax2.set_title("刻み幅と誤差")
    ax2.legend()
    fig.tight_layout()
    return fig
