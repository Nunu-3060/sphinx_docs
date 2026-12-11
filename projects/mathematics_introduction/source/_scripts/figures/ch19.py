"""第 19 章 計算の数学 の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from figures import common  # noqa: F401


def complexity_growth() -> Figure:
    """代表的な計算量の関数 n, n log n, n^2, n^3, 2^n の増え方を対数軸で比べる."""
    n = np.arange(1, 51, dtype=float)
    curves = [
        (n, '$n$'),
        (np.where(n > 1, n * np.log2(n), np.nan), r'$n \log_2 n$'),  # n = 1 では 0 なので描かない
        (n ** 2, '$n^2$'),
        (n ** 3, '$n^3$'),
        (2 ** n, '$2^n$'),
    ]
    fig, ax = plt.subplots(figsize=(8, 4.8), layout='constrained')
    for values, label in curves:
        ax.plot(n, values, lw=2, label=label)
        ax.annotate(label, (n[-1], values[-1]), xytext=(4, 0), textcoords='offset points', va='center')
    ax.axhline(1e9, color='gray', ls=':', lw=1)
    ax.text(2, 1.6e9, '10 億回（1 秒程度の計算の目安）', color='gray', fontsize=9)
    ax.set_yscale('log')
    ax.set_xlim(1, 56)
    ax.set_ylim(0.5, 1e16)
    ax.set_xlabel('入力の大きさ n')
    ax.set_ylabel('計算の手数（対数目盛）')
    ax.set_title('計算量の増え方：多項式と指数関数')
    ax.grid(True, which='major', alpha=0.3)
    ax.legend(loc='upper left')
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch19_complexity_growth': complexity_growth,
}
