"""2 章: 浮動小数点数の相対的な間隔 spacing(x) / x の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from machine_epsilon import machine_epsilon  # examples/ch02_floating_point/machine_epsilon.py
from matplotlib.figure import Figure

import fig_common


def create_figure() -> Figure:
    """x を 0.25 から 16 まで変えたときの spacing(x) / x を描く."""
    eps = machine_epsilon()
    x = np.geomspace(0.25, 16.0, 4000)
    rel = np.spacing(x) / x
    fig, ax = plt.subplots()
    ax.plot(x, rel / eps, color=fig_common.BLUE, label="spacing(x) / x")
    ax.axhline(1.0, color=fig_common.GRAY, linestyle="--", linewidth=1.0, label=r"$\varepsilon_{\mathrm{mach}}$")
    ax.axhline(0.5, color=fig_common.ORANGE, linestyle=":", linewidth=1.2,
               label=r"$\varepsilon_{\mathrm{mach}} / 2$")
    ax.set_xscale("log", base=2)
    ax.set_xlabel("x")
    ax.set_ylabel(r"相対的な間隔（$\varepsilon_{\mathrm{mach}}$ を 1 とする）")
    ax.set_ylim(0.0, 1.2)
    ax.legend(loc="lower right")
    ax.set_title("隣り合う倍精度の数の相対的な間隔")
    return fig
