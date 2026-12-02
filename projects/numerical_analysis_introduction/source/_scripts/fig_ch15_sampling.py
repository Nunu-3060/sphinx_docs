"""15 章: 逆関数法と棄却法で作った乱数の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from mc_sampling import BETA25_MAX, beta25_pdf, inverse_transform_exponential

import fig_common

FORMAT = "png"


def create_figure() -> Figure:
    """左: 逆関数法による指数分布のヒストグラム、右: 棄却法の採択・棄却の様子."""
    rng = np.random.default_rng(1502)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT))

    lam = 2.0
    x = inverse_transform_exponential(lam, 20_000, rng)
    ax1.hist(x, bins=60, range=(0.0, 3.0), density=True, color=fig_common.BLUE, alpha=0.6, label="標本（20000 個）")
    t = np.linspace(0.0, 3.0, 300)
    ax1.plot(t, lam * np.exp(-lam * t), color=fig_common.ORANGE, label=r"密度 $2 e^{-2x}$")
    ax1.set_xlabel("$x$")
    ax1.set_ylabel("確率密度")
    ax1.set_title("逆関数法（指数分布）")
    ax1.legend()

    n = 1500
    u = rng.uniform(0.0, 1.0, n)
    v = rng.uniform(0.0, BETA25_MAX, n)
    ok = v <= beta25_pdf(u)
    ax2.scatter(u[ok], v[ok], s=4, color=fig_common.BLUE, label=f"採択（{ok.sum()} 点）")
    ax2.scatter(u[~ok], v[~ok], s=4, color=fig_common.GRAY, alpha=0.5, label=f"棄却（{(~ok).sum()} 点）")
    s = np.linspace(0.0, 1.0, 300)
    ax2.plot(s, beta25_pdf(s), color=fig_common.ORANGE, label="密度 Beta(2, 5)")
    ax2.axhline(BETA25_MAX, color=fig_common.RED, linestyle="--", linewidth=1.0, label=f"上界 M = {BETA25_MAX:.3f}")
    ax2.set_xlabel("$x$")
    ax2.set_ylabel("$y$")
    ax2.set_ylim(0.0, 3.3)
    ax2.set_title("棄却法（ベータ分布）")
    ax2.legend(loc="upper center", ncol=2, fontsize=8)
    fig.tight_layout()
    return fig
