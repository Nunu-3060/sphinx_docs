"""放射性崩壊の確率的シミュレーションと半減期.

目的:
    個々の原子核は「いつ崩壊するか」を予測できず、単位時間あたり一定の確率で崩壊する。
    それでも原子核の数が多いと、残っている数は指数関数 N0 exp(-lambda t) に従って減ることを確かめる。
扱う物理法則:
    崩壊定数 lambda と半減期 T_half の関係 T_half = ln 2 / lambda。
実行方法:
    python radioactive_decay.py           # グラフをウィンドウに表示する
    python radioactive_decay.py --save    # radioactive_decay.png に保存する
関連する章:
    第 17 章 原子核物理と素粒子物理
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

IntArray = npt.NDArray[np.int64]

HALF_LIFE = 10.0  # 半減期 [任意の時間単位]
DT = 0.1  # 時間刻み
STEPS = 600


def simulate(n0: int, rng: np.random.Generator) -> IntArray:
    """n0 個の原子核から始めて、各時刻に残っている原子核の数を返す."""
    decay_constant = np.log(2.0) / HALF_LIFE
    probability = 1.0 - np.exp(-decay_constant * DT)  # 1 ステップの間に崩壊する確率
    remaining = np.empty(STEPS + 1, dtype=np.int64)
    remaining[0] = n0
    for i in range(STEPS):
        # 残っている原子核それぞれが独立に崩壊するので、崩壊数は二項分布に従う
        remaining[i + 1] = remaining[i] - rng.binomial(remaining[i], probability)
    return remaining


def main() -> None:
    parser = argparse.ArgumentParser(description='放射性崩壊のシミュレーション')
    parser.add_argument('--save', action='store_true', help='radioactive_decay.png に保存する')
    args = parser.parse_args()

    rng = np.random.default_rng(7)
    t = np.arange(STEPS + 1) * DT
    fig, ax = plt.subplots(figsize=(7, 4))
    for n0 in (20, 200, 100000):
        remaining = simulate(n0, rng)
        ax.step(t, remaining / n0, where='post', label=f'N0 = {n0}')
    ax.plot(t, np.exp(-np.log(2.0) / HALF_LIFE * t), color='black', linestyle='--', label='exp(-lambda t)')
    for k in range(1, 6):
        ax.axvline(k * HALF_LIFE, color='gray', linewidth=0.5)
    ax.set_xlabel(f'time (half-life = {HALF_LIFE:.0f})')
    ax.set_ylabel('N / N0')
    ax.grid(True, axis='y')
    ax.legend(fontsize='small')
    fig.tight_layout()

    if args.save:
        fig.savefig('radioactive_decay.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
