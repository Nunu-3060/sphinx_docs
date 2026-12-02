"""12 章: 調和振動子の長時間のエネルギー誤差の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from ode_symplectic import explicit_euler_qp, harmonic_energy, harmonic_force, rk4_qp, symplectic_euler, velocity_verlet

import fig_common


def create_figure() -> Figure:
    """それまでの最大のエネルギーの相対誤差を時刻に対して両対数で描く."""
    h = 0.25
    fig, ax = plt.subplots()
    cases = [
        ("前進オイラー法", explicit_euler_qp, 100.0),
        ("シンプレクティック・オイラー法", symplectic_euler, 10000.0),
        ("速度 Verlet 法", velocity_verlet, 10000.0),
        ("RK4", rk4_qp, 10000.0),
    ]
    for name, method, T in cases:
        n = int(round(T / h))
        q, p = method(harmonic_force, 1.0, 0.0, h, n)
        err = np.maximum.accumulate(np.abs(harmonic_energy(q, p) - 0.5) / 0.5)
        idx = np.unique(np.geomspace(1, n, 400).astype(int))  # 対数軸で均等になるように間引く
        ax.loglog(idx * h, err[idx], label=name)
    fig_common.loglog_slope(ax, 1.0, 3e-6, 1.0, length=1000.0, label="傾き 1")
    ax.set_ylim(1e-6, 1e2)
    ax.set_xlabel("時刻 $t$")
    ax.set_ylabel(r"$\max_{s \leq t} |H(s) - H_0| / H_0$")
    ax.set_title(f"調和振動子、刻み幅 h = {h}")
    ax.legend(fontsize=8)
    return fig
