"""3 章: 1 次収束・超 1 次収束・2 次収束の誤差の推移の図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
from convergence_order import SQRT2, fixed_point_cos, fixed_point_solution, newton_sqrt2, secant_sqrt2
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """左に反復回数と誤差（片対数）、右に e_k と e_(k+1) の関係（両対数）を描く."""
    x_star = fixed_point_solution()
    cases = {
        "不動点反復（1 次）": [abs(x - x_star) for x in fixed_point_cos(1.0, 30)],
        "割線法（約 1.618 次）": [abs(x - SQRT2) for x in secant_sqrt2(1.0, 1.5, 6)],
        "ニュートン法（2 次）": [abs(x - SQRT2) for x in newton_sqrt2(1.0, 5)],
    }
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.5, fig_common.HEIGHT))
    for (name, errors), marker in zip(cases.items(), ["o", "s", "^"]):
        e = [x for x in errors if x > 1e-15]  # 丸め誤差の水準に達した点は除く
        ax1.semilogy(range(len(e)), e, marker=marker, markersize=4, label=name)
        ax2.loglog(e[:-1], e[1:], marker=marker, markersize=4)  # 凡例は左の図と共通
    ax1.set_xlabel("反復回数 k")
    ax1.set_ylabel(r"誤差 $e_k$")
    ax1.set_title("反復回数と誤差")
    ax1.legend()
    # 目安線 e_(k+1) = C e_k^p（C はそれぞれの反復の漸近的な誤差定数に近い値）
    ek = [1e-13, 1e-1]
    guides = [(1.0, 0.674, ":", "傾き 1"), ((1 + math.sqrt(5)) / 2, 0.6, "-.", "傾き 1.618"), (2.0, 0.354, "--", "傾き 2")]
    for p, c, style, text in guides:
        ax2.plot(ek, [c * e**p for e in ek], linestyle=style, color=fig_common.GRAY, linewidth=1.0, label=text)
    ax2.legend(loc="upper left", fontsize=8)
    ax2.set_xlim(1e-13, 1.0)
    ax2.set_ylim(1e-13, 1.0)
    ax2.set_xlabel(r"$e_k$")
    ax2.set_ylabel(r"$e_{k+1}$")
    ax2.set_title(r"$e_k$ と $e_{k+1}$ の関係（傾き = 収束次数）")
    fig.tight_layout()
    return fig
