"""第 13 章 微分方程式と力学系 の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from scipy.integrate import solve_ivp

from figures import common  # noqa: F401


def pendulum(t: float, state: np.ndarray) -> list[float]:
    """振り子の運動方程式 θ'' = -sin θ を 1 階の連立方程式として表す."""
    theta, omega = state
    return [float(omega), float(-np.sin(theta))]


def pendulum_phase() -> Figure:
    """振り子の相図 (ベクトル場と代表的な軌道) を描く."""
    fig, ax = plt.subplots(figsize=(9, 5))
    th, om = np.meshgrid(np.linspace(-2 * np.pi, 2 * np.pi, 33), np.linspace(-3, 3, 21))
    u, v = om, -np.sin(th)
    speed = np.hypot(u, v)
    speed[speed == 0] = 1.0
    ax.quiver(th, om, u / speed, v / speed, color='lightgray', angles='xy', scale=40, width=0.0025)

    # エネルギー E = ω²/2 - cos θ が一定の曲線が軌道になる。E < 1 は往復運動、E > 1 は回転運動
    t_span = (0.0, 40.0)
    t_eval = np.linspace(*t_span, 4000)
    for amp in (0.5, 1.2, 2.0, 2.8):
        sol = solve_ivp(pendulum, t_span, [amp, 0.0], t_eval=t_eval, rtol=1e-9, atol=1e-9)
        for shift in (-2 * np.pi, 0.0, 2 * np.pi):
            ax.plot(sol.y[0] + shift, sol.y[1], color='tab:blue', lw=1.3)
    for w0 in (2.3, 2.8):
        for sign in (1, -1):
            sol = solve_ivp(pendulum, (0.0, 20.0), [-3 * np.pi * sign, sign * w0], max_step=0.01, rtol=1e-9)
            ax.plot(sol.y[0], sol.y[1], color='tab:green', lw=1.3)
    # セパラトリクス (E = 1)：往復運動と回転運動の境界
    th_s = np.linspace(-2 * np.pi, 2 * np.pi, 800)
    sep = 2 * np.abs(np.cos(th_s / 2))
    ax.plot(th_s, sep, color='tab:red', lw=1.8, ls='--', label='セパラトリクス（境界）')
    ax.plot(th_s, -sep, color='tab:red', lw=1.8, ls='--')

    ax.plot([-2 * np.pi, 0, 2 * np.pi], [0, 0, 0], 'o', color='black', ms=7, label='安定な平衡点（真下）')
    ax.plot([-np.pi, np.pi], [0, 0], 'o', color='white', markeredgecolor='black', ms=7,
            label='不安定な平衡点（真上）')
    ax.plot([], [], color='tab:blue', label='往復運動（閉じた軌道）')
    ax.plot([], [], color='tab:green', label='回転運動')

    ax.set_xlim(-2 * np.pi, 2 * np.pi)
    ax.set_ylim(-3, 3)
    ax.set_xticks(np.arange(-2, 3) * np.pi)
    ax.set_xticklabels([r'$-2\pi$', r'$-\pi$', '$0$', r'$\pi$', r'$2\pi$'])
    ax.set_xlabel(r'角度 $\theta$')
    ax.set_ylabel(r'角速度 $\omega = d\theta/dt$')
    ax.set_title(r'振り子 $\theta^{\prime\prime} = -\sin\theta$ の相図')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.14), ncol=3, fontsize=9)
    fig.tight_layout()
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch13_pendulum_phase': pendulum_phase,
}
