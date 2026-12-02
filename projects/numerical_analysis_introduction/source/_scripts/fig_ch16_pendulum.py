"""16 章: 非線形振り子の周期と位相図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from pendulum import energy, period_exact, period_numerical

import fig_common


def create_figure() -> Figure:
    """左: 周期と振幅の関係、右: 位相図（エネルギーの等高線）."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT))

    deg = np.linspace(1.0, 178.0, 300)
    th = np.radians(deg)
    exact = np.array([period_exact(t) for t in th]) / (2.0 * np.pi)
    ax1.plot(deg, exact, label=r"厳密解 $4K(\sin^2(\theta_0/2))$")
    pts = np.array([10.0, 30.0, 60.0, 90.0, 120.0, 150.0, 170.0])
    num = [period_numerical(np.radians(d)) / (2.0 * np.pi) for d in pts]
    ax1.plot(pts, num, "o", label="数値解（solve_ivp、イベント検出）")
    ax1.plot(deg, 1.0 + th**2 / 16.0, "--", label=r"近似 $1 + \theta_0^2/16$")
    ax1.axhline(1.0, color=fig_common.GRAY, linewidth=1.0, linestyle=":", label="小振幅（線形）")
    ax1.set_xlabel(r"振幅 $\theta_0$ [度]")
    ax1.set_ylabel(r"周期 $T / 2\pi$")
    ax1.set_ylim(0.9, 3.5)
    ax1.set_title("周期の振幅依存性")
    ax1.legend(loc="upper left")

    t = np.linspace(-2.0 * np.pi, 2.0 * np.pi, 400)
    w = np.linspace(-3.0, 3.0, 300)
    T, W = np.meshgrid(t, w)
    E = energy(T, W)
    ax2.contour(T, W, E, levels=np.linspace(-0.9, 2.5, 14), colors=fig_common.BLUE, linewidths=0.7)
    ax2.contour(T, W, E, levels=[1.0], colors=fig_common.RED, linewidths=1.5)
    ax2.plot([], [], color=fig_common.RED, label="セパラトリクス $E = 1$")
    ax2.set_xlabel(r"角度 $\theta$")
    ax2.set_ylabel(r"角速度 $\omega$")
    ax2.set_xticks(np.pi * np.array([-2, -1, 0, 1, 2]))
    ax2.set_xticklabels([r"$-2\pi$", r"$-\pi$", "0", r"$\pi$", r"$2\pi$"])
    ax2.set_title(r"位相図（$E = \omega^2/2 - \cos\theta$ の等高線）")
    ax2.legend(loc="upper right")
    fig.tight_layout()
    return fig
