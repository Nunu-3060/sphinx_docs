"""2 章: 小さな 2 進浮動小数点数の体系の数直線上の分布の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
from float_representation import toy_float_numbers  # examples/ch02_floating_point/float_representation.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """仮数部 3 ビット、指数 -2 から 2 の体系の正の数を数直線上に描く."""
    p, e_min, e_max = 3, -2, 2
    values = toy_float_numbers(p, e_min, e_max)
    normal_min = 2.0**e_min
    fig, ax = plt.subplots(figsize=(fig_common.WIDTH * 1.4, 2.0))
    sub = values[values < normal_min]
    nor = values[values >= normal_min]
    ax.vlines(nor, 0, 1, color=fig_common.BLUE, linewidth=1.5, label="正規化数")
    ax.vlines(sub, 0, 1, color=fig_common.ORANGE, linewidth=1.5, label="非正規化数")
    ax.vlines([0.0], 0, 1, color="black", linewidth=1.5, label="0")
    for e in range(e_min, e_max + 1):
        ax.annotate(f"$2^{{{e}}}$", (2.0**e, 1.06), ha="center", fontsize=10)
    ax.set_ylim(0, 1.4)
    ax.set_yticks([])
    ax.set_xlim(-0.1, float(values.max()) * 1.03)
    ax.grid(False)
    ax.legend(loc="upper right", ncol=3, fontsize=8)
    ax.set_title("仮数部 p = 3 ビット、指数 -2 ～ 2 の正の浮動小数点数")
    return fig
