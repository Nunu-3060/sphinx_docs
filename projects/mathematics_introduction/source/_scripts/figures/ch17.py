"""第 17 章 確率論 の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from figures import common  # noqa: F401


def law_of_large_numbers() -> Figure:
    """サイコロを振ったときの標本平均が期待値 3.5 に近づく様子 (複数系列)."""
    rng = np.random.default_rng(17)
    n = 10_000
    trials = np.arange(1, n + 1)
    fig, ax = plt.subplots(figsize=(8, 4.5), layout='constrained')
    for _ in range(5):
        rolls = rng.integers(1, 7, size=n)
        ax.plot(trials, np.cumsum(rolls) / trials, lw=1)
    ax.axhline(3.5, color='black', ls='--', lw=1.2, label='期待値 3.5')
    ax.set_xscale('log')
    ax.set_xlim(1, n)
    ax.set_ylim(1, 6)
    ax.set_xlabel('サイコロを振った回数 n（対数目盛）')
    ax.set_ylabel('出た目の平均')
    ax.set_title('大数の法則：標本平均は期待値に近づく（5 系列）')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch17_law_of_large_numbers': law_of_large_numbers,
}
