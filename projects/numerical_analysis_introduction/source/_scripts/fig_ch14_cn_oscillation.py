"""14 章: 不連続な初期値に対するクランク・ニコルソン法の振動の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from heat_1d import heat_theta  # examples/ch14_pde/heat_1d.py
from matplotlib.figure import Figure

import fig_common


def exact_constant(x: npt.NDArray[np.float64], t: float) -> npt.NDArray[np.float64]:
    """初期値 1（境界値 0）の熱方程式の厳密解（フーリエ級数）."""
    u = np.zeros_like(x)
    for k in range(1, 2001, 2):
        kp = k * np.pi
        u += 4.0 / kp * np.exp(-kp**2 * t) * np.sin(kp * x)
    return u


def create_figure() -> Figure:
    """dt = 0.01（r = 25）で 1 ステップ・5 ステップ後の解を比べる."""
    n = 50
    dx = 1.0 / n
    dt = 0.01
    r = dt / dx**2
    x = np.linspace(0.0, 1.0, n + 1)
    u0 = np.ones(n + 1)
    u0[0] = u0[-1] = 0.0
    xf = np.linspace(0.0, 1.0, 801)
    fig, axes = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.2, 3.4), sharey=True)
    for ax, nsteps in zip(axes, (1, 5)):
        t = nsteps * dt
        ax.plot(xf, exact_constant(xf, t), color=fig_common.GRAY, label="厳密解")
        ax.plot(x, heat_theta(u0, r, nsteps, 1.0), "o-", markersize=2.5, linewidth=1.0,
                color=fig_common.GREEN, label="後退オイラー法")
        ax.plot(x, heat_theta(u0, r, nsteps, 0.5), "s-", markersize=2.5, linewidth=1.0,
                color=fig_common.RED, label="クランク・ニコルソン法")
        ax.set_title(f"{nsteps} ステップ後（t = {t:.2f}、r = {r:.0f}）")
        ax.set_xlabel("x")
        ax.legend(fontsize=8, loc="lower center")
    axes[0].set_ylabel("u")
    fig.tight_layout()
    return fig
