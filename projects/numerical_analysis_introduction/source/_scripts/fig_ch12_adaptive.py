"""12 章: 埋め込み型ルンゲ・クッタ法による刻み幅の自動制御の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from ode_adaptive_rk import bs23, exact_pulse, f_pulse

import fig_common


def create_figure() -> Figure:
    """パルス入力の問題の解（受理したステップの点）と刻み幅の推移を描く."""
    res = bs23(f_pulse, 0.0, 10.0, np.array([1.0]), rtol=1e-4, atol=1e-7)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(fig_common.WIDTH, 5.2), sharex=True)
    tt = np.linspace(0.0, 10.0, 1000)
    ax1.plot(tt, exact_pulse(tt), color=fig_common.BLUE, label="厳密解")
    ax1.plot(res.t, res.Y[:, 0], "o", color=fig_common.ORANGE, markersize=3,
             label=f"BS3(2) 法の受理点（{res.n_accept} 点）")
    ax1.set_ylabel("$y$")
    ax1.legend()
    ax1.set_title(r"$y' = -0.5y + 10\,e^{-((t-5)/0.1)^2}$、rtol $= 10^{-4}$")
    ax2.semilogy(res.t[1:], np.diff(res.t), ".-", color=fig_common.GREEN)
    ax2.set_xlabel("$t$")
    ax2.set_ylabel("刻み幅 $h$")
    fig.tight_layout()
    return fig
