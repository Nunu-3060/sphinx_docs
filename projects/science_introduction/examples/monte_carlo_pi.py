"""モンテカルロ法による円周率の推定.

目的:
    乱数を使って円周率 π を推定し、誤差が試行回数 N の平方根に反比例して
    (1/√N のように) 小さくなることを確かめる。
方法:
    1 辺 1 の正方形に一様乱数で N 個の点を打ち、原点を中心とする半径 1 の四分円に入った割合 p を数える。
    四分円の面積は π/4 なので、π ≈ 4p と推定できる (モンテカルロ法)。
    N ごとに 20 回推定し、誤差の 2 乗平均の平方根 (RMS) を求める。
実行方法:
    python monte_carlo_pi.py           # グラフをウィンドウに表示する
    python monte_carlo_pi.py --save    # monte_carlo_pi.png に保存する
関連する章:
    第 9 章 統計学と計算機科学・情報科学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

REPEATS = 20  # 誤差を評価するための、N ごとのくり返し回数
SEED = 6


def estimate_pi(rng: np.random.Generator, n_points: int) -> float:
    """n_points 個の一様乱数の点から π を推定する."""
    x = rng.random(n_points)
    y = rng.random(n_points)
    inside = np.count_nonzero(x**2 + y**2 <= 1.0)
    return 4.0 * inside / n_points


def rms_error(rng: np.random.Generator, n_points: int) -> float:
    """推定を REPEATS 回くり返し、π との誤差の RMS を返す."""
    errors = np.array([estimate_pi(rng, n_points) - np.pi for _ in range(REPEATS)])
    return float(np.sqrt(np.mean(errors**2)))


def main() -> None:
    parser = argparse.ArgumentParser(description='モンテカルロ法による円周率の推定')
    parser.add_argument('--save', action='store_true', help='monte_carlo_pi.png に保存する')
    args = parser.parse_args()

    rng = np.random.default_rng(SEED)
    ns = np.logspace(1, 6, 11).astype(int)
    errors = np.array([rms_error(rng, int(n)) for n in ns])
    for n, err in zip(ns, errors):
        print(f'N = {n:8d}: RMS error = {err:.5f}')
    print(f'one estimate with N = 1000000: pi = {estimate_pi(rng, 1_000_000):.5f}')

    fig, (ax_points, ax_error) = plt.subplots(1, 2, figsize=(10, 4.5))
    n_show = 2000
    x = rng.random(n_show)
    y = rng.random(n_show)
    inside = x**2 + y**2 <= 1.0
    ax_points.scatter(x[inside], y[inside], s=3, color='tab:blue', label='inside')
    ax_points.scatter(x[~inside], y[~inside], s=3, color='tab:orange', label='outside')
    angle = np.linspace(0.0, np.pi / 2, 200)
    ax_points.plot(np.cos(angle), np.sin(angle), 'k-', linewidth=1)
    ax_points.set_aspect('equal')
    ax_points.set_xlim(0.0, 1.0)
    ax_points.set_ylim(0.0, 1.0)
    ax_points.set_title(f'N = {n_show}: pi = {4.0 * inside.mean():.3f}')
    ax_points.legend(fontsize='small', loc='lower left')

    # 理論値: 誤差の標準偏差は sqrt(pi (4 - pi) / N)
    reference = np.sqrt(np.pi * (4.0 - np.pi) / ns)
    ax_error.loglog(ns, errors, 'o', label=f'RMS error ({REPEATS} runs)')
    ax_error.loglog(ns, reference, '--', color='gray', label='theory: 1.64 / sqrt(N)')
    ax_error.set_xlabel('number of points N')
    ax_error.set_ylabel('error of the estimate of pi')
    ax_error.set_title('Error decreases as 1/sqrt(N)')
    ax_error.legend(fontsize='small')
    ax_error.grid(True, which='both', alpha=0.4)
    fig.tight_layout()

    if args.save:
        fig.savefig('monte_carlo_pi.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
