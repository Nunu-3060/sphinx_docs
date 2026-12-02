"""12 章: オイラー法が接線に沿って進む様子の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from ode_euler import euler, exact_test, f_test

import fig_common


def create_figure() -> Figure:
    """y' = -2ty を刻み幅 0.4 のオイラー法で解いた折れ線と厳密解を描く."""
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH, 3.6))
    tt = np.linspace(0.0, 2.0, 400)
    ax.plot(tt, [exact_test(s) for s in tt], color=fig_common.BLUE, label=r"厳密解 $y = e^{-t^2}$")
    t, Y = euler(f_test, 0.0, 2.0, np.array([1.0]), 5)
    ax.plot(t, Y[:, 0], "o-", color=fig_common.ORANGE, label=r"オイラー法（$h = 0.4$）")
    # 各点を通る厳密解（同じ微分方程式の別の解 y = C exp(-t^2)）を細線で描く
    for k in range(1, len(t) - 1):
        c = Y[k, 0] / exact_test(float(t[k]))
        seg = np.linspace(t[k], 2.0, 100)
        ax.plot(seg, [c * exact_test(s) for s in seg], color=fig_common.GRAY, linewidth=0.8, linestyle=":")
    ax.plot([], [], color=fig_common.GRAY, linewidth=0.8, linestyle=":", label="各点を通る別の解曲線")
    ax.set_xlabel("$t$")
    ax.set_ylabel("$y$")
    ax.legend()
    return fig
