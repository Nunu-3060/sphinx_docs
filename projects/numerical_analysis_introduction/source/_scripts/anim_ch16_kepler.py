"""16 章: ケプラー問題の軌道（オイラー法・RK4・Verlet 法）の動画."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from kepler import ECC, PERIOD, STEPPERS, energy, initial_state, integrate
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.artist import Artist

import fig_common

N_PER = 200  # 1 周期あたりのステップ数
N_PERIODS = 10
N_FRAMES = 250  # 20 fps で 12.5 秒


def create_animation(path: Path) -> None:
    """3 つの手法で計算した軌道が伸びていく様子を mp4 に保存する."""
    y0 = initial_state()
    dt = PERIOD / N_PER
    n_steps = N_PER * N_PERIODS
    E0 = energy(y0)[0]
    results = {name: integrate(step, y0, dt, n_steps) for name, step in STEPPERS.items()}

    nu = np.linspace(0.0, 2.0 * np.pi, 300)
    r = (1.0 - ECC**2) / (1.0 + ECC * np.cos(nu))
    fig, axes = plt.subplots(1, 3, figsize=(6.4, 3.6))
    colors = [fig_common.RED, fig_common.BLUE, fig_common.GREEN]
    lines, dots, texts = [], [], []
    for ax, name, color in zip(axes, results, colors):
        ax.plot(r * np.cos(nu), r * np.sin(nu), "--", color=fig_common.GRAY, linewidth=0.8)
        ax.plot(0.0, 0.0, "*", color=fig_common.ORANGE, markersize=8)
        (line,) = ax.plot([], [], color=color, linewidth=0.8)
        (dot,) = ax.plot([], [], "o", color=color, markersize=4)
        lines.append(line)
        dots.append(dot)
        texts.append(ax.text(0.03, 0.03, "", transform=ax.transAxes, fontsize=7))
        ax.set_xlim(-2.4, 1.0)
        ax.set_ylim(-1.7, 1.7)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(name, fontsize=10)
    title = fig.suptitle("", fontsize=10)
    fig.tight_layout()

    def update(frame: int) -> list[Artist]:
        k = int(round(frame * n_steps / (N_FRAMES - 1)))
        for (name, Y), line, dot, text in zip(results.items(), lines, dots, texts):
            line.set_data(Y[: k + 1, 0], Y[: k + 1, 1])
            dot.set_data([Y[k, 0]], [Y[k, 1]])
            text.set_text(f"エネルギーの誤差 {energy(Y[k])[0] - E0:+.1e}")
        title.set_text(f"離心率 {ECC}、刻み幅 T/{N_PER}、{k * dt / PERIOD:4.1f} 周期")
        return [*lines, *dots, *texts, title]

    anim = FuncAnimation(fig, update, frames=N_FRAMES, blit=False)
    anim.save(str(path), writer=FFMpegWriter(fps=20, bitrate=600))
    plt.close(fig)
