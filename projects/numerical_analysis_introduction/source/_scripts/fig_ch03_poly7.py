"""3 章: (x - 1)^7 を展開形と因数分解形で評価した結果の比較の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from ill_vs_unstable import POLY7, horner  # examples/ch03_conditioning/ill_vs_unstable.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """x = 1 の近くで 2 つの評価方法の値を描く."""
    x = np.linspace(1.0 - 0.01, 1.0 + 0.01, 801)
    fig, ax = plt.subplots()
    ax.plot(x, horner(POLY7, x), ".", markersize=2.5, color=fig_common.BLUE, label="展開形（ホーナー法）")
    ax.plot(x, (x - 1.0) ** 7, color=fig_common.ORANGE, linewidth=2.0, label=r"因数分解形 $(x - 1)^7$")
    ax.set_xlabel("x")
    ax.set_ylabel("p(x)")
    ax.set_title(r"$p(x) = (x - 1)^7$ の評価（x = 1 の近く）")
    ax.legend(loc="upper left")
    return fig
