"""4 章: 複素平面でのニュートン法の吸引領域（z^3 = 1）の図."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import ListedColormap, Normalize, to_rgb
from matplotlib.figure import Figure
from newton_basin import ROOTS, newton_basin

import fig_common

FORMAT = "png"  # 格子点が多いので PNG で保存する


def create_figure() -> Figure:
    """各初期値が収束した根で色分けし、収束までの反復回数を明るさで表す."""
    n = 600
    lim = 2.0
    root_index, iterations = newton_basin(-lim, lim, -lim, lim, n, max_iter=40)
    # 根ごとの色（収束しなかった点は黒）。反復回数が多いほど暗くする
    base = np.array([to_rgb(c) for c in (fig_common.BLUE, fig_common.ORANGE, fig_common.GREEN)])
    shade = np.clip(1.0 - (iterations - 1) / 25.0, 0.35, 1.0)
    rgb = np.zeros((n, n, 3))
    for j in range(3):
        mask = root_index == j
        rgb[mask] = base[j] * shade[mask, np.newaxis] + (1.0 - shade[mask, np.newaxis]) * 0.05
    fig, ax = plt.subplots(figsize=(5.2, 5.0))
    ax.imshow(rgb, extent=(-lim, lim, -lim, lim), origin="lower", interpolation="nearest")
    ax.plot(ROOTS.real, ROOTS.imag, "o", color="white", markeredgecolor="black", markersize=7)
    # 凡例の代わりに色の対応を示す
    cmap = ListedColormap(base)
    sm = ScalarMappable(cmap=cmap, norm=Normalize(-0.5, 2.5))
    cbar = fig.colorbar(sm, ax=ax, ticks=[0, 1, 2], fraction=0.046, pad=0.04)
    cbar.ax.set_yticklabels(["1", r"$e^{2\pi i/3}$", r"$e^{-2\pi i/3}$"])
    cbar.set_label("収束先の根")
    ax.set_xlabel(r"$\mathrm{Re}\, z_0$")
    ax.set_ylabel(r"$\mathrm{Im}\, z_0$")
    ax.grid(False)
    return fig
