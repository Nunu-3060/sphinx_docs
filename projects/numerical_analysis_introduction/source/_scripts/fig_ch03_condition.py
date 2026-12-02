"""3 章: いくつかの関数の相対条件数を x の関数として描いた図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from condition_number import relative_condition_number  # examples/ch03_conditioning/condition_number.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """sqrt、exp、log、sin の相対条件数を片対数で描く."""
    cases = [
        ("sqrt(x)", math.sqrt, lambda x: 0.5 / math.sqrt(x)),
        ("exp(x)", math.exp, math.exp),
        ("log(x)", math.log, lambda x: 1.0 / x),
        ("sin(x)", math.sin, math.cos),
    ]
    # 関数値が 0 になる点（log の x = 1、sin の x = pi）を避けた格子
    xs = np.linspace(0.05, 4.0, 2000)
    xs = xs[(np.abs(xs - 1.0) > 1e-4) & (np.abs(xs - math.pi) > 1e-4)]
    fig, ax = plt.subplots()
    for name, f, df in cases:
        kappa = [relative_condition_number(f, df, float(x)) for x in xs]
        ax.semilogy(xs, kappa, label=name)
    ax.axvline(1.0, color=fig_common.GRAY, linestyle=":", linewidth=1.0)
    ax.axvline(math.pi, color=fig_common.GRAY, linestyle=":", linewidth=1.0)
    ax.set_ylim(1e-2, 1e4)
    ax.set_xlabel("x")
    ax.set_ylabel(r"相対条件数 $\kappa_f(x)$")
    ax.set_title("関数の値を求める問題の相対条件数")
    ax.legend(loc="upper left")
    return fig
