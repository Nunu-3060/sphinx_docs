"""中心極限定理と信頼区間.

目的:
    標本平均の分布が標本の大きさ n とともに正規分布に近づくこと (中心極限定理) と、
    95 % 信頼区間が真の平均を含む割合が約 95 % になることを確かめる。
    (母集団の分布が非対称なので、n が小さいとこの割合は 95 % をやや下回る。)
方法:
    平均 1 の指数分布 (右に裾の長い分布) を母集団とし、大きさ n の標本を乱数で多数回とる。
    信頼区間は t 分布を使って「標本平均 ± t × 標準誤差」で求める。
実行方法:
    python measurement_error.py           # グラフをウィンドウに表示する
    python measurement_error.py --save    # measurement_error.png に保存する
関連する章:
    第 4 章 測定・誤差・統計
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy import stats

FloatArray = npt.NDArray[np.float64]

TRUE_MEAN = 1.0  # 母集団 (指数分布) の真の平均
SEED = 2


def sample_means(rng: np.random.Generator, n: int, trials: int) -> FloatArray:
    """大きさ n の標本を trials 回とり、それぞれの標本平均を返す."""
    samples = rng.exponential(TRUE_MEAN, size=(trials, n))
    return samples.mean(axis=1)


def confidence_interval(sample: FloatArray, level: float = 0.95) -> tuple[float, float]:
    """標本から母平均の信頼区間 (下限, 上限) を t 分布で求める."""
    n = sample.size
    mean = float(sample.mean())
    standard_error = float(sample.std(ddof=1)) / np.sqrt(n)
    t_value = float(stats.t.ppf(0.5 + level / 2, df=n - 1))
    return mean - t_value * standard_error, mean + t_value * standard_error


def coverage(rng: np.random.Generator, n: int, trials: int) -> float:
    """95 % 信頼区間を trials 回作り、真の平均を含んだ割合を返す."""
    hits = 0
    for _ in range(trials):
        low, high = confidence_interval(rng.exponential(TRUE_MEAN, n))
        if low <= TRUE_MEAN <= high:
            hits += 1
    return hits / trials


def main() -> None:
    parser = argparse.ArgumentParser(description='中心極限定理と信頼区間')
    parser.add_argument('--save', action='store_true', help='measurement_error.png に保存する')
    args = parser.parse_args()

    rng = np.random.default_rng(SEED)
    n_ci = 30  # 信頼区間を作るときの標本の大きさ
    for n in (10, 30, 100):
        print(f'n = {n:3d}: coverage of 95 % CI = {coverage(rng, n, 2000):.3f}')

    fig, (ax_hist, ax_ci) = plt.subplots(1, 2, figsize=(10, 4.5))
    bins = np.linspace(0.0, 4.0, 81)
    for n in (1, 5, 30):
        ax_hist.hist(sample_means(rng, n, 20000), bins=bins, density=True, histtype='step',
                     linewidth=1.5, label=f'n = {n}')
    x = np.linspace(0.0, 4.0, 400)
    ax_hist.plot(x, stats.norm.pdf(x, TRUE_MEAN, TRUE_MEAN / np.sqrt(30)), 'k--', linewidth=1,
                 label='normal (n = 30)')
    ax_hist.set_xlabel('sample mean')
    ax_hist.set_ylabel('density')
    ax_hist.set_title('Distribution of sample means')
    ax_hist.legend(fontsize='small')

    for i in range(100):
        low, high = confidence_interval(rng.exponential(TRUE_MEAN, n_ci))
        color = 'tab:blue' if low <= TRUE_MEAN <= high else 'red'
        ax_ci.plot([low, high], [i, i], color=color, linewidth=1.5)
    ax_ci.axvline(TRUE_MEAN, color='black', linestyle='--', linewidth=1)
    ax_ci.set_xlabel('95 % confidence interval of the mean')
    ax_ci.set_ylabel('experiment')
    ax_ci.set_title(f'100 intervals (n = {n_ci}), red: miss the true mean')
    fig.tight_layout()

    if args.save:
        fig.savefig('measurement_error.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
