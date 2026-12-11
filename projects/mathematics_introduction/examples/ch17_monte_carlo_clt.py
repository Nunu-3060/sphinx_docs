"""モンテカルロ法による円周率の推定と、中心極限定理の数値実験.

目的:
    1. 乱数を使って円周率を推定し、誤差が試行回数 N に対しておよそ 1/sqrt(N) で小さくなることを見る。
    2. 一様分布に従う確率変数 n 個の和を標準化すると、n が大きくなるにつれて分布が標準正規分布に近づく
       (中心極限定理) ことをヒストグラムで見る。

方法:
    1. 正方形 [0, 1]^2 に一様に点を打ち、4 分の 1 円 x^2 + y^2 <= 1 に入った割合の 4 倍を円周率の推定値とする。
       N を変えて独立に何度も推定し、誤差の 2 乗平均の平方根 (RMS) を両対数グラフに描く。
    2. 区間 [0, 1] の一様分布 (平均 1/2、分散 1/12) に従う n 個の和 S_n を (S_n - n/2) / sqrt(n/12) と
       標準化し、n = 1, 2, 5, 30 のヒストグラムを標準正規分布の密度関数と重ねて描く。

実行方法:
    python ch17_monte_carlo_clt.py          # 図をウィンドウに表示する
    python ch17_monte_carlo_clt.py --save   # 図を ch17_monte_carlo_clt.png に保存する

関連する章:
    第 17 章 確率論
"""

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from plot_utils import parse_save_flag, show_or_save

SEED = 2026
REPEATS = 200  # 各 N での推定の繰り返し回数


def estimate_pi(n_points: int, rng: np.random.Generator) -> float:
    """n_points 個の一様乱数の点から円周率を推定する."""
    xy = rng.random((n_points, 2))
    inside = np.count_nonzero((xy ** 2).sum(axis=1) <= 1.0)
    return 4.0 * inside / n_points


def pi_rms_errors(sizes: list[int], rng: np.random.Generator) -> list[float]:
    """各 N について REPEATS 回推定し、誤差の 2 乗平均の平方根を返す."""
    errors = []
    for n in sizes:
        estimates = np.array([estimate_pi(n, rng) for _ in range(REPEATS)])
        errors.append(float(np.sqrt(np.mean((estimates - math.pi) ** 2))))
    return errors


def plot_pi_error(ax: Axes, rng: np.random.Generator) -> None:
    """モンテカルロ法の誤差と 1/sqrt(N) の比較を両対数グラフに描く."""
    sizes = [10 ** k for k in range(1, 6)] + [3 * 10 ** k for k in range(1, 5)]
    sizes.sort()
    errors = pi_rms_errors(sizes, rng)
    for n, err in zip(sizes, errors):
        print(f'N = {n:6d}: RMS error = {err:.5f}, error * sqrt(N) = {err * math.sqrt(n):.3f}')
    n_arr = np.array(sizes, dtype=float)
    # 理論値: 1 点あたりの分散は 16 p (1 - p), p = pi/4
    p = math.pi / 4
    ax.loglog(n_arr, errors, 'o-', label='推定の誤差 (RMS)')
    ax.loglog(n_arr, 4 * math.sqrt(p * (1 - p)) / np.sqrt(n_arr), '--', label=r'理論値 $\propto 1/\sqrt{N}$')
    ax.set_xlabel('点の数 N')
    ax.set_ylabel('誤差')
    ax.set_title('モンテカルロ法による円周率の推定')
    ax.grid(True, which='both', alpha=0.3)
    ax.legend()


def plot_clt(axes: list[Axes], rng: np.random.Generator) -> None:
    """一様分布の和を標準化したヒストグラムと標準正規分布の密度を描く."""
    samples = 100_000
    x = np.linspace(-4, 4, 400)
    density = np.exp(-x ** 2 / 2) / math.sqrt(2 * math.pi)
    for ax, n in zip(axes, [1, 2, 5, 30]):
        s = rng.random((samples, n)).sum(axis=1)
        z = (s - n / 2) / math.sqrt(n / 12)
        ax.hist(z, bins=60, range=(-4, 4), density=True, alpha=0.6, label='標準化した和')
        ax.plot(x, density, 'r-', lw=1.5, label='標準正規分布')
        ax.set_title(f'一様分布 {n} 個の和')
        ax.set_xlim(-4, 4)
        ax.set_ylim(0, 0.55)
    axes[0].legend(loc='upper left', fontsize=8)


def main() -> None:
    """2 つの数値実験を行い、1 枚の図にまとめる."""
    save = parse_save_flag('モンテカルロ法と中心極限定理の数値実験')
    rng = np.random.default_rng(SEED)
    fig: Figure = plt.figure(figsize=(12, 5), layout='constrained')
    gs = fig.add_gridspec(2, 3, width_ratios=[1.6, 1, 1])
    plot_pi_error(fig.add_subplot(gs[:, 0]), rng)
    clt_axes = [fig.add_subplot(gs[i, j]) for i in range(2) for j in (1, 2)]
    plot_clt(clt_axes, rng)
    fig.suptitle('左：モンテカルロ法の誤差　右：中心極限定理（標準化した和のヒストグラム）')
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
