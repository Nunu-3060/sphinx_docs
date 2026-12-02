"""14 章: 両端を固定した弦の波動方程式の陽解法の動画."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.artist import Artist
from wave_1d import dalembert_fixed, gaussian, wave_solve  # examples/ch14_pde/wave_1d.py

import fig_common


def create_animation(path: Path) -> None:
    """細かい格子（N = 200）と粗い格子（N = 50）の解を厳密解と比べる（nu = 0.5）.

    1 コマは 0.01 秒で、細かい格子の 4 ステップ、粗い格子の 1 ステップに当たる。
    """
    t_total, frames = 2.0, 201
    xf = np.linspace(0.0, 1.0, 801)
    cases = [(200, 0.5, fig_common.BLUE), (50, 0.5, fig_common.RED)]
    grids = []
    for n, nu, _ in cases:
        x = np.linspace(0.0, 1.0, n + 1)
        dt = nu / n
        _, saved = wave_solve(gaussian(x), nu, round(t_total / dt), save_every=1)
        grids.append((x, dt, saved))

    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    (l_ex,) = ax.plot(xf, gaussian(xf), color=fig_common.GRAY, linewidth=2.0, label="厳密解")
    lines = []
    for (n, nu, color), (x, _, saved) in zip(cases, grids):
        (ln,) = ax.plot(x, saved[0], color=color, linewidth=1.0, label=rf"$N = {n}$、$\nu = {nu}$")
        lines.append(ln)
    label = ax.text(0.02, 0.92, "", transform=ax.transAxes, fontsize=9)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-1.1, 1.1)
    ax.set_xlabel("x")
    ax.set_ylabel("u")
    ax.set_title(r"波動方程式 $u_{tt} = u_{xx}$（両端固定、中心差分）", fontsize=10)
    ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()

    def update(frame: int) -> list[Artist]:
        t = t_total * frame / (frames - 1)
        l_ex.set_ydata(dalembert_fixed(gaussian, xf, t))
        for ln, (_, dt, saved) in zip(lines, grids):
            ln.set_ydata(saved[min(int(round(t / dt)), len(saved) - 1)])
        label.set_text(f"t = {t:.3f}")
        return [l_ex, *lines, label]

    anim = FuncAnimation(fig, update, frames=frames, blit=False)
    anim.save(str(path), writer=FFMpegWriter(fps=20, bitrate=800))
    plt.close(fig)
