"""12 章: ルンゲ・クッタ法と線形多段法の収束次数の図."""

from __future__ import annotations

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from ode_multistep import abm3_pece, adams_bashforth
from ode_runge_kutta import EULER, HEUN, RK4, Vector, exact_oscillator, f_oscillator, rk_solve

import fig_common


def create_figure() -> Figure:
    """刻み幅と関数評価回数に対する終端の誤差を描く."""
    y0 = np.array([1.0, 0.0])
    exact = exact_oscillator(10.0)
    ns = np.array([25, 50, 100, 200, 400, 800, 1600])
    # (名前, 解法, 1 ステップあたりの f の評価回数, マーカー)
    methods: list[tuple[str, Callable[[int], tuple[Vector, Vector]], int, str]] = [
        ("オイラー法", lambda n: rk_solve(f_oscillator, 0.0, 10.0, y0, n, EULER), 1, "o"),
        ("ホイン法", lambda n: rk_solve(f_oscillator, 0.0, 10.0, y0, n, HEUN), 2, "s"),
        ("RK4", lambda n: rk_solve(f_oscillator, 0.0, 10.0, y0, n, RK4), 4, "^"),
        ("AB2", lambda n: adams_bashforth(f_oscillator, 0.0, 10.0, y0, n, 2), 1, "v"),
        ("AB3", lambda n: adams_bashforth(f_oscillator, 0.0, 10.0, y0, n, 3), 1, "D"),
        ("AB3 + AM3（PECE）", lambda n: abm3_pece(f_oscillator, 0.0, 10.0, y0, n), 2, "x"),
    ]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, 4.2))
    slopes = {"オイラー法": 1, "ホイン法": 2, "RK4": 4}
    for name, solver, evals, marker in methods:
        errs = np.array([np.linalg.norm(solver(int(n))[1][-1] - exact) for n in ns])
        ax1.loglog(10.0 / ns, errs, marker=marker, label=name)
        ax2.loglog(evals * ns, errs, marker=marker, label=name)
        if name in slopes:
            # 最も細かい刻み幅の点の少し下に、理論上の傾きの目安線を描く
            p = slopes[name]
            h0, e0 = 10.0 / float(ns[-1]), 0.25 * float(errs[-1])
            fig_common.loglog_slope(ax1, h0, e0, p, length=8.0)
            ax1.text(h0 * 9.0, e0 * 8.0**p, f"傾き {p}", color=fig_common.GRAY, fontsize=8, va="center")
    ax1.set_xlabel("刻み幅 $h$")
    ax1.set_ylabel("t = 10 での誤差")
    ax1.set_title("刻み幅に対する誤差")
    ax2.set_xlabel("f の評価回数")
    ax2.set_title("計算量（f の評価回数）に対する誤差")
    ax2.legend(fontsize=8)
    fig.tight_layout()
    return fig
