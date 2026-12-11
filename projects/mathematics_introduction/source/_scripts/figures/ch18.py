"""第 18 章 統計学 の図."""

from collections.abc import Callable

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from scipy import stats

from figures import common  # noqa: F401


def confidence_intervals() -> Figure:
    """正規母集団から標本を 100 回取り、平均の 95% 信頼区間 (t 分布) を並べる."""
    rng = np.random.default_rng(18)
    mu, sigma, n, experiments = 50.0, 10.0, 20, 100
    t = float(stats.t.ppf(0.975, df=n - 1))
    fig, ax = plt.subplots(figsize=(9, 4.8), layout='constrained')
    misses = 0
    for i in range(experiments):
        sample = rng.normal(mu, sigma, size=n)
        mean = float(sample.mean())
        half = t * float(sample.std(ddof=1)) / np.sqrt(n)
        covered = mean - half <= mu <= mean + half
        misses += not covered
        color = 'tab:blue' if covered else 'tab:red'
        ax.plot([i + 1, i + 1], [mean - half, mean + half], color=color, lw=1.6 if covered else 2.4)
        ax.plot(i + 1, mean, 'o', color=color, ms=2.5)
    ax.axhline(mu, color='black', ls='--', lw=1, label=f'真の平均 μ = {mu:g}')
    ax.plot([], [], color='tab:blue', label='μ を含む区間')
    ax.plot([], [], color='tab:red', lw=2.4, label=f'μ を含まない区間（{misses} 個）')
    ax.set_xlim(0, experiments + 1)
    ax.set_xlabel('実験の番号（各回 n = 20 の標本）')
    ax.set_ylabel('平均の 95% 信頼区間')
    ax.set_title('100 回の実験で作った 95% 信頼区間')
    ax.legend(loc='lower right', ncols=3, fontsize=9)
    ax.set_ylim(mu - 17, mu + 15)
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch18_confidence_intervals': confidence_intervals,
}
