"""ベイズ推論による硬貨の表の確率の推定.

目的:
    表が出る確率 θ が分からない硬貨を投げ、結果が増えるにつれて
    θ についての確信 (事後分布) が更新され、真の値の近くに集まっていく様子を見る。
方法:
    真の値 θ = 0.7 の硬貨を乱数で 100 回投げる。
    事前分布を一様分布 (Beta(1, 1)) とし、0, 1, 5, 20, 100 回投げた後の事後分布を
    θ の格子点上で「事前分布 × 尤度」を計算して正規化することで求める (グリッド計算)。
実行方法:
    python bayes_update.py           # グラフをウィンドウに表示する
    python bayes_update.py --save    # bayes_update.png に保存する
関連する章:
    第 4 章 測定・誤差・統計
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

TRUE_THETA = 0.7  # 表が出る真の確率
SEED = 4


def posterior(theta: FloatArray, heads: int, tosses: int) -> FloatArray:
    """一様事前分布のもとで、tosses 回中 heads 回表が出た後の事後分布 (確率密度) を返す.

    theta は 0〜1 の等間隔の格子点である。
    """
    prior = np.ones_like(theta)
    likelihood = theta**heads * (1.0 - theta) ** (tosses - heads)
    unnormalized = prior * likelihood
    d_theta = theta[1] - theta[0]
    density: FloatArray = unnormalized / (unnormalized.sum() * d_theta)
    return density


def main() -> None:
    parser = argparse.ArgumentParser(description='ベイズ推論による硬貨の表の確率の推定')
    parser.add_argument('--save', action='store_true', help='bayes_update.png に保存する')
    args = parser.parse_args()

    rng = np.random.default_rng(SEED)
    outcomes = rng.random(100) < TRUE_THETA  # True が表
    theta = np.linspace(0.0, 1.0, 1001)
    d_theta = theta[1] - theta[0]

    fig, ax = plt.subplots(figsize=(7, 4.5))
    for tosses in (0, 1, 5, 20, 100):
        heads = int(outcomes[:tosses].sum())
        density = posterior(theta, heads, tosses)
        mean = float(np.sum(theta * density) * d_theta)
        print(f'{tosses:3d} tosses, {heads:3d} heads: posterior mean = {mean:.3f}')
        ax.plot(theta, density, label=f'n = {tosses} ({heads} heads)')
    ax.axvline(TRUE_THETA, color='black', linestyle='--', linewidth=1, label='true value 0.7')
    ax.set_xlabel('probability of heads, theta')
    ax.set_ylabel('posterior density')
    ax.set_title('Bayesian updating from a uniform prior')
    ax.legend(title='tosses n', fontsize='small')
    ax.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('bayes_update.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
