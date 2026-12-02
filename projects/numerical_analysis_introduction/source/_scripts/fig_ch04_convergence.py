"""4 章: 二分法・不動点反復・ニュートン法・割線法の誤差の推移（片対数グラフ）."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from root_convergence import EXACT, error_histories

import fig_common

MARKERS = {"二分法": "o", "不動点反復": "s", "ニュートン法": "^", "割線法": "D"}


def create_figure() -> Figure:
    """f(x) = x - cos x に対する 4 つの手法の誤差 |x_k - x*| を反復回数に対して描く."""
    histories = error_histories()
    fig, ax = plt.subplots()
    for name, errors in histories.items():
        ks = [k for k, e in enumerate(errors) if e > 0.0]  # 誤差 0 は対数軸に描けないので除く
        ax.semilogy(ks, [errors[k] for k in ks], marker=MARKERS[name], markersize=4, label=name)
    level = 2.0**-52 * EXACT
    ax.axhline(level, color=fig_common.GRAY, linestyle="--", linewidth=1.0)
    ax.text(30, level * 0.08, r"$\varepsilon_{\mathrm{mach}} |x^*|$", color=fig_common.GRAY)
    ax.set_xlabel(r"反復回数 $k$")
    ax.set_ylabel(r"誤差 $|x_k - x^*|$")
    ax.set_xlim(-1, 50)
    ax.set_ylim(1e-17, 2.0)
    ax.legend()
    return fig
