"""16 章: 2 次元熱伝導（上の辺を加熱した板）の温度分布の時間変化の動画."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from heat_2d import grid, plate_initial, steady_state, theta_stepper
from matplotlib.animation import FFMpegWriter, FuncAnimation
from matplotlib.artist import Artist

import fig_common

N = 63  # 内部の格子点の数（各方向）
DT = 0.001  # 時間刻み（後退オイラー法）
N_FRAMES = 240  # 20 fps で 12 秒
STEPS_PER_FRAME = 1  # 1 コマあたりのステップ数（最後のコマは t = 0.239）


def create_animation(path: Path) -> None:
    """左に温度分布、右に中心線 x = 1/2 上の温度を描いた動画を mp4 に保存する."""
    x, _ = grid(N)
    U = plate_initial(N)
    Us = steady_state(U)
    step = theta_stepper(N, DT, 1.0)
    c = (N + 1) // 2  # x = 1/2 の列

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 3.6), gridspec_kw={"width_ratios": [1.15, 1.0]})
    im = ax1.imshow(U, origin="lower", extent=(0.0, 1.0, 0.0, 1.0), cmap="inferno", vmin=0.0, vmax=1.0)
    fig.colorbar(im, ax=ax1, shrink=0.8)
    ax1.set_xticks([0.0, 0.5, 1.0])
    ax1.set_yticks([0.0, 0.5, 1.0])
    ax1.grid(False)
    ax1.axvline(0.5, color="white", linewidth=0.6, linestyle=":")
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("$y$")
    ax2.plot(Us[:, c], x, "--", color=fig_common.GRAY, label="定常解")
    (line,) = ax2.plot(U[:, c], x, color=fig_common.RED, label="数値解")
    ax2.set_xlim(-0.02, 1.02)
    ax2.set_ylim(0.0, 1.0)
    ax2.set_xlabel("温度 $u(1/2, y)$")
    ax2.set_ylabel("$y$")
    ax2.legend(loc="lower right", fontsize=8)
    title = fig.suptitle("", fontsize=10)
    fig.tight_layout()

    # 先に全コマの温度分布を計算しておく
    frames = [U]
    for _ in range(N_FRAMES - 1):
        for _ in range(STEPS_PER_FRAME):
            U = step(U)
        frames.append(U)

    def update(frame: int) -> list[Artist]:
        V = frames[frame]
        im.set_data(V)
        line.set_data(V[:, c], x)
        t = frame * STEPS_PER_FRAME * DT
        title.set_text(f"上の辺を温度 1 に保った板（後退オイラー法、h = 1/{N + 1}）  t = {t:.3f}")
        return [im, line, title]

    anim = FuncAnimation(fig, update, frames=N_FRAMES, blit=False)
    anim.save(str(path), writer=FFMpegWriter(fps=20, bitrate=600))
    plt.close(fig)
