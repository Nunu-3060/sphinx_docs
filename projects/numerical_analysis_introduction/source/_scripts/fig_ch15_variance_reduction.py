"""15 章: 分散減少法の効果の図."""

from __future__ import annotations

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from mc_variance_reduction import (
    exp_control_variate,
    exp_plain,
    tail_importance,
    tail_plain,
    tail_probability_exact,
)

import fig_common

Estimator = Callable[[int, np.random.Generator], tuple[float, float]]


def _relative_rms(func: Estimator, exact: float, ns: list[int], repeats: int, rng: np.random.Generator) -> list[float]:
    """標本数ごとの相対 RMS 誤差を repeats 回の試行から求める."""
    out = []
    for n in ns:
        est = np.array([func(n, rng)[0] for _ in range(repeats)])
        out.append(float(np.sqrt(np.mean((est - exact) ** 2)) / exact))
    return out


def create_figure() -> Figure:
    """左: 裾の確率（素朴な方法と重点サンプリング）、右: 制御変量."""
    rng = np.random.default_rng(1505)
    ns = [10**k for k in range(2, 7)]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(fig_common.WIDTH * 1.4, fig_common.HEIGHT))

    c = 4.0
    p = tail_probability_exact(c)

    def plain(n: int, g: np.random.Generator) -> tuple[float, float]:
        return tail_plain(c, n, g)

    def importance(n: int, g: np.random.Generator) -> tuple[float, float]:
        return tail_importance(c, n, g)

    ax1.loglog(ns, _relative_rms(plain, p, ns, 50, rng), "o-", label="素朴な方法")
    ax1.loglog(ns, _relative_rms(importance, p, ns, 50, rng), "s-", label="重点サンプリング")
    ax1.set_xlabel("標本数 $N$")
    ax1.set_ylabel("相対 RMS 誤差（50 回の試行）")
    ax1.set_title(r"$P(Z > 4) \approx 3.2\times 10^{-5}$")
    ax1.legend()

    e1 = np.e - 1.0
    ax2.loglog(ns, _relative_rms(exp_plain, e1, ns, 50, rng), "o-", label="素朴な方法")
    ax2.loglog(ns, _relative_rms(exp_control_variate, e1, ns, 50, rng), "s-", label="制御変量 $U$")
    ax2.set_xlabel("標本数 $N$")
    ax2.set_ylabel("相対 RMS 誤差（50 回の試行）")
    ax2.set_title(r"$E[e^U] = e - 1$")
    ax2.legend()
    fig.tight_layout()
    return fig
