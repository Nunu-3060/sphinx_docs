"""16 章: ケプラー問題のエネルギー誤差と近日点の移動の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from kepler import PERIOD, STEPPERS, energy, initial_state, integrate, perihelion_angle
from matplotlib.figure import Figure

import fig_common

N_PER = 500
N_PERIODS = 20


def create_figure() -> Figure:
    """左: エネルギーの誤差の絶対値、右: 近日点の方向の角度の変化."""
    y0 = initial_state()
    dt = PERIOD / N_PER
    E0 = energy(y0)[0]
    w0 = perihelion_angle(y0)[0]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT))
    colors = [fig_common.RED, fig_common.BLUE, fig_common.GREEN]
    for (name, step), color in zip(STEPPERS.items(), colors):
        Y = integrate(step, y0, dt, N_PER * N_PERIODS)
        t = np.arange(Y.shape[0]) * dt / PERIOD
        dE = np.abs(energy(Y) - E0)
        ax1.semilogy(t[1::5], dE[1::5], color=color, linewidth=0.8, label=name)
        dw = np.degrees(np.unwrap(perihelion_angle(Y)) - w0)
        ax2.plot(t, dw, color=color, linewidth=1.0, label=name)
    ax1.set_xlabel("時刻（周期を単位とする）")
    ax1.set_ylabel(r"$|E - E_0|$")
    ax1.set_title(f"エネルギーの誤差（刻み幅 $T/{N_PER}$）")
    ax1.legend(loc="lower right")
    ax2.set_xlabel("時刻（周期を単位とする）")
    ax2.set_ylabel("近日点の方向の変化 [度]")
    ax2.set_ylim(-3.0, 3.0)
    ax2.set_title("近日点の移動（軌道の歳差）")
    ax2.legend(loc="lower left")
    fig.tight_layout()
    return fig
