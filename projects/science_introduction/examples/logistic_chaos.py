"""ロジスティック写像とカオス.

目的:
    単純な決定論的な規則からでも、予測が難しい複雑な振る舞い (カオス) が生じること、
    初期値のわずかな差が急速に拡大すること (初期値鋭敏性) を確かめる。
方法:
    ロジスティック写像 x_{n+1} = r x_n (1 - x_n) をくり返し計算する。
    分岐図: r = 2.5〜4.0 の各値で、はじめの 500 回を捨てた後の 200 回分の x を描く。
    初期値鋭敏性: r = 4.0 で、初期値が 1e-10 だけ異なる 2 つの軌道の差を片対数グラフに描く。
実行方法:
    python logistic_chaos.py           # グラフをウィンドウに表示する
    python logistic_chaos.py --save    # logistic_chaos.png に保存する
関連する章:
    第 28 章 科学の限界と未解決問題
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def logistic_map(r: float | FloatArray, x: FloatArray) -> FloatArray:
    """ロジスティック写像を 1 回適用した値 r x (1 - x) を返す."""
    result: FloatArray = r * x * (1.0 - x)
    return result


def bifurcation(r_values: FloatArray, n_transient: int = 500,
                n_keep: int = 200) -> tuple[FloatArray, FloatArray]:
    """分岐図の点 (r, x) を返す. 各 r で n_transient 回捨てた後の n_keep 回分を集める."""
    x = np.full_like(r_values, 0.5)
    for _ in range(n_transient):
        x = logistic_map(r_values, x)
    xs = np.empty((n_keep, r_values.size))
    for i in range(n_keep):
        x = logistic_map(r_values, x)
        xs[i] = x
    rs = np.broadcast_to(r_values, xs.shape)
    return rs.ravel(), xs.ravel()


def trajectory(r: float, x0: FloatArray, n_steps: int) -> FloatArray:
    """初期値 x0 (複数可) からの軌道を返す. 形は (n_steps + 1, 初期値の数) である."""
    xs = np.empty((n_steps + 1, x0.size))
    xs[0] = x0
    for n in range(n_steps):
        xs[n + 1] = logistic_map(r, xs[n])
    return xs


def main() -> None:
    parser = argparse.ArgumentParser(description='ロジスティック写像とカオス')
    parser.add_argument('--save', action='store_true', help='logistic_chaos.png に保存する')
    args = parser.parse_args()

    rs, xs = bifurcation(np.linspace(2.5, 4.0, 1500))
    delta0 = 1e-10
    orbits = trajectory(4.0, np.array([0.3, 0.3 + delta0]), 60)
    difference = np.abs(orbits[:, 1] - orbits[:, 0])
    first_large = int(np.argmax(difference > 0.1))
    print(f'r = 4.0: difference exceeds 0.1 at n = {first_large} (1e-10 * 2^n = 0.1 at n = '
          f'{np.log2(0.1 / delta0):.1f})')

    fig, (ax_bif, ax_diff) = plt.subplots(1, 2, figsize=(11, 4.5))
    ax_bif.plot(rs, xs, ',', color='black', alpha=0.3)
    ax_bif.set_xlim(2.5, 4.0)
    ax_bif.set_ylim(0.0, 1.0)
    ax_bif.set_xlabel('r')
    ax_bif.set_ylabel('x (after transient)')
    ax_bif.set_title('Bifurcation diagram')

    n = np.arange(orbits.shape[0])
    ax_diff.semilogy(n, difference, 'o-', markersize=3, label='|x_n - x\'_n|')
    ax_diff.semilogy(n, delta0 * 2.0**n, '--', color='gray', label='1e-10 * 2^n')
    ax_diff.set_ylim(1e-11, 10.0)
    ax_diff.set_xlabel('n')
    ax_diff.set_ylabel('difference of two orbits')
    ax_diff.set_title('r = 4.0, initial difference 1e-10')
    ax_diff.legend(fontsize='small')
    ax_diff.grid(True, which='both', alpha=0.4)
    fig.tight_layout()

    if args.save:
        fig.savefig('logistic_chaos.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
