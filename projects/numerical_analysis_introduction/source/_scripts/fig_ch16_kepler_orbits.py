"""16 章: ケプラー問題の軌道（オイラー法・RK4・Verlet 法）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from kepler import ECC, PERIOD, STEPPERS, initial_state, integrate
from matplotlib.figure import Figure

import fig_common

N_PER = 200  # 1 周期あたりのステップ数（動画と同じ）
N_PERIODS = 10


def exact_orbit(e: float = ECC) -> tuple[np.ndarray, np.ndarray]:
    """厳密な楕円軌道（焦点が原点、a = 1）の座標."""
    nu = np.linspace(0.0, 2.0 * np.pi, 400)
    r = (1.0 - e**2) / (1.0 + e * np.cos(nu))
    return r * np.cos(nu), r * np.sin(nu)


def create_figure() -> Figure:
    """3 つの手法で 10 周期分を計算した軌道を並べる."""
    y0 = initial_state()
    dt = PERIOD / N_PER
    ex, ey = exact_orbit()
    fig, axes = plt.subplots(1, 3, figsize=(fig_common.WIDTH * 1.6, fig_common.HEIGHT))
    colors = [fig_common.RED, fig_common.BLUE, fig_common.GREEN]
    for ax, (name, step), color in zip(axes, STEPPERS.items(), colors):
        Y = integrate(step, y0, dt, N_PER * N_PERIODS)
        ax.plot(ex, ey, "--", color=fig_common.GRAY, linewidth=1.0, label="厳密な軌道")
        ax.plot(Y[:, 0], Y[:, 1], color=color, linewidth=0.8, label=name)
        ax.plot(0.0, 0.0, "*", color=fig_common.ORANGE, markersize=10)
        ax.set_aspect("equal", adjustable="datalim")
        ax.set_title(f"{name}")
        ax.set_xlabel("$x$")
        ax.legend(loc="upper right", fontsize=8)
    axes[0].set_ylabel("$y$")
    fig.suptitle(f"離心率 {ECC}、刻み幅 $T/{N_PER}$、{N_PERIODS} 周期")
    fig.tight_layout()
    return fig
