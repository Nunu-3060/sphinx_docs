"""14 章: 移流方程式の厳密解・風上差分・ラックス・ヴェンドロフ法を比べる動画."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from advection_1d import gaussian_pulse, square_pulse, step_lax_wendroff, step_upwind  # examples/ch14_pde
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.artist import Artist

import fig_common

Array = npt.NDArray[np.float64]


def _initial(x: Array) -> Array:
    """矩形パルスとガウス型パルスを並べた初期値."""
    return square_pulse(x) + gaussian_pulse(x, center=0.65, width=0.05)


def create_animation(path: Path) -> None:
    """N = 200、nu = 0.8 で 1 周期（250 ステップ）移流させる様子を mp4 に保存する."""
    n, nu = 200, 0.8
    x = np.arange(n) / n
    dt = nu / n  # c = 1
    nsteps = round(1.0 / dt)
    u_up = _initial(x)
    u_lw = _initial(x)

    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    (l_ex,) = ax.plot(x, _initial(x), color=fig_common.GRAY, linewidth=1.5, label="厳密解")
    (l_up,) = ax.plot(x, u_up, color=fig_common.ORANGE, label="風上差分")
    (l_lw,) = ax.plot(x, u_lw, color=fig_common.GREEN, label="ラックス・ヴェンドロフ法")
    label = ax.text(0.02, 0.92, "", transform=ax.transAxes, fontsize=9)
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(-0.3, 1.35)
    ax.set_xlabel("x")
    ax.set_ylabel("u")
    ax.set_title(r"移流方程式 $u_t + u_x = 0$（周期境界、$N = 200$、$\nu = 0.8$）", fontsize=10)
    ax.legend(fontsize=8, loc="upper right")
    fig.tight_layout()

    state = {"up": u_up, "lw": u_lw}

    def update(frame: int) -> list[Artist]:
        if frame > 0:
            state["up"] = step_upwind(state["up"], nu)
            state["lw"] = step_lax_wendroff(state["lw"], nu)
        t = frame * dt
        l_ex.set_ydata(_initial((x - t) % 1.0))
        l_up.set_ydata(state["up"])
        l_lw.set_ydata(state["lw"])
        label.set_text(f"t = {t:.3f}")
        return [l_ex, l_up, l_lw, label]

    anim = FuncAnimation(fig, update, frames=nsteps + 1, blit=False)
    anim.save(str(path), writer=FFMpegWriter(fps=20, bitrate=800))
    plt.close(fig)
