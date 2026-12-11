"""素数の個数 π(x) を数え、素数定理の近似 x/log x と li(x) と比べる.

目的:
    x 以下の素数の個数 π(x) が、x が大きくなるにつれて x/log x や対数積分 li(x) にどれほど近づくかを見る。

方法:
    エラトステネスの篩を numpy で実装して 10^6 以下の素数をすべて求め、累積和で π(x) を作る。
    li(x) = ∫_0^x dt/log t (主値) は scipy.special.expi を使い li(x) = Ei(log x) として計算する。
    π(x)、x/log x、li(x) をグラフに描き、いくつかの x で比の値を表示する。

実行方法:
    python ch09_primes.py          # 結果を表示し、グラフをウィンドウに表示する
    python ch09_primes.py --save   # グラフを ch09_primes.png に保存する

関連する章:
    第 9 章 数論 (素数の分布と素数定理)
"""

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.figure import Figure
from scipy.special import expi

from plot_utils import parse_save_flag, show_or_save

N = 10**6


def sieve(n: int) -> npt.NDArray[np.bool_]:
    """エラトステネスの篩. 長さ n + 1 の配列で、k が素数なら is_prime[k] が True."""
    is_prime = np.ones(n + 1, dtype=np.bool_)
    is_prime[:2] = False
    for p in range(2, int(n**0.5) + 1):
        if is_prime[p]:
            is_prime[p * p::p] = False  # p の倍数 (p² 以上) を消す
    return is_prime


def prime_counting(is_prime: npt.NDArray[np.bool_]) -> npt.NDArray[np.int64]:
    """π(x) (x 以下の素数の個数) を x = 0, 1, ..., n について返す."""
    return np.cumsum(is_prime, dtype=np.int64)


def li(x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """対数積分 li(x) = Ei(log x) (x > 1)."""
    return np.asarray(expi(np.log(x)), dtype=np.float64)


def plot(pi: npt.NDArray[np.int64]) -> Figure:
    """π(x) と x/log x、li(x) を比べるグラフを描く."""
    x = np.linspace(2, N, 2000)
    pi_x = pi[x.astype(np.int64)]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax1.plot(x, pi_x, label='π(x)', color='black', linewidth=2)
    ax1.plot(x, x / np.log(x), label='x / log x', linestyle='--')
    ax1.plot(x, li(x), label='li(x)', linestyle=':', linewidth=2)
    ax1.set_xlabel('x')
    ax1.set_ylabel('個数')
    ax1.set_title('x 以下の素数の個数')
    ax1.legend()
    ax1.grid(alpha=0.3)

    x2 = np.unique(np.logspace(1, 6, 600).astype(np.int64)).astype(np.float64)
    pi2 = pi[x2.astype(np.int64)]
    ax2.plot(x2, pi2 / (x2 / np.log(x2)), label='π(x) / (x / log x)')
    ax2.plot(x2, pi2 / li(x2), label='π(x) / li(x)')
    ax2.axhline(1.0, color='gray', linewidth=1)
    ax2.set_xscale('log')
    ax2.set_xlabel('x (対数目盛)')
    ax2.set_ylabel('比')
    ax2.set_title('比はどちらも 1 に近づく')
    ax2.legend()
    ax2.grid(alpha=0.3)
    fig.tight_layout()
    return fig


def main() -> None:
    """10^6 までの素数を数え、近似式と比べる."""
    save = parse_save_flag('素数の個数 π(x) を x/log x、li(x) と比べる')
    is_prime = sieve(N)
    pi = prime_counting(is_prime)
    print(f'最初の 10 個の素数: {np.flatnonzero(is_prime)[:10].tolist()}')
    print(f'{"x":>9} {"pi(x)":>8} {"x/log x":>10} {"li(x)":>10} {"pi/(x/log x)":>13} {"pi/li":>7}')
    for k in range(2, 7):
        x = 10**k
        approx = x / np.log(x)
        li_x = float(li(np.array([float(x)]))[0])
        print(f'{x:>9} {pi[x]:>8} {approx:>10.1f} {li_x:>10.1f} {pi[x] / approx:>13.4f} {pi[x] / li_x:>7.4f}')
    fig = plot(pi)
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
