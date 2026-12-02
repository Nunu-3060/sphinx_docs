"""14 章: 熱方程式の FTCS の安定（r = 0.4）と不安定（r = 0.55）を並べた動画."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from heat_1d import ftcs_step, hat_exact, hat_initial  # examples/ch14_pde/heat_1d.py
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.artist import Artist

import fig_common

Array = npt.NDArray[np.float64]


def _history(u0: Array, r: float, nsteps: int) -> list[Array]:
    """FTCS の全ステップの解を返す（発散したら以降は計算しない）."""
    states = [u0.copy()]
    u = u0.copy()
    for _ in range(nsteps):
        if np.max(np.abs(u)) > 1e3:
            break
        u = ftcs_step(u, r)
        states.append(u.copy())
    return states


def create_animation(path: Path) -> None:
    """2 つの拡散数で FTCS を同じ時刻まで進める様子を mp4 に保存する."""
    n = 40
    dx = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    xf = np.linspace(0.0, 1.0, 401)
    u0 = hat_initial(x)
    t_total, frames = 0.03, 240
    rates = (0.4, 0.55)
    dts = [r * dx**2 for r in rates]
    histories = [_history(u0, r, int(t_total / dt) + 1) for r, dt in zip(rates, dts)]

    fig, axes = plt.subplots(1, 2, figsize=(6.4, 3.6), sharey=True)
    exact_lines = []
    num_lines = []
    labels = []
    for ax, r in zip(axes, rates):
        (le,) = ax.plot(xf, hat_exact(xf, 0.0), color=fig_common.GRAY, linewidth=1.0, label="厳密解")
        (ln,) = ax.plot(x, u0, "o-", markersize=3, linewidth=1.0, color=fig_common.BLUE if r <= 0.5
                        else fig_common.RED, label="FTCS")
        exact_lines.append(le)
        num_lines.append(ln)
        ax.set_title(f"r = {r}" + ("（安定）" if r <= 0.5 else "（不安定）"), fontsize=10)
        ax.set_xlabel("x")
        ax.set_ylim(-0.8, 1.3)
        ax.legend(fontsize=8, loc="upper right")
        labels.append(ax.text(0.03, 0.04, "", transform=ax.transAxes, fontsize=8))
    axes[0].set_ylabel("u")
    fig.tight_layout()

    def update(frame: int) -> list[Artist]:
        t = t_total * frame / (frames - 1)
        artists: list[Artist] = []
        for k in range(2):
            step = min(int(round(t / dts[k])), len(histories[k]) - 1)
            u = histories[k][step]
            num_lines[k].set_ydata(u)
            exact_lines[k].set_ydata(hat_exact(xf, step * dts[k], terms=101))
            text = f"t = {step * dts[k]:.4f}（{step} ステップ）"
            if np.max(np.abs(u)) > 1.3:
                text += f"  max|u| = {np.max(np.abs(u)):.1e}"
            labels[k].set_text(text)
            artists.extend([num_lines[k], exact_lines[k], labels[k]])
        return artists

    anim = FuncAnimation(fig, update, frames=frames, blit=False)
    anim.save(str(path), writer=FFMpegWriter(fps=20, bitrate=800))
    plt.close(fig)
