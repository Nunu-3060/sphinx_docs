"""ランダムウォークと拡散.

目的:
    でたらめに歩く粒子 (ランダムウォーク) の集まりでは、出発点からの距離の 2 乗の平均
    (平均二乗変位) が歩数に比例して増えること (拡散) を確かめる。
方法:
    2 次元の正方格子の上で、各歩行者が 1 歩ごとに上下左右のどれかに等確率で 1 だけ動く。
    2000 人の歩行者を 1000 歩ずつ動かし、歩数 n ごとに平均二乗変位を求める。
    理論的には平均二乗変位は n に等しい (1 歩の長さが 1 のとき)。
実行方法:
    python random_walk_diffusion.py           # グラフをウィンドウに表示する
    python random_walk_diffusion.py --save    # random_walk_diffusion.png に保存する
関連する章:
    第 23 章 分野同士の関係
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]
IntArray = npt.NDArray[np.int64]

N_WALKERS = 2000
N_STEPS = 1000
SEED = 11

# 1 歩の動き: 右、左、上、下
MOVES: IntArray = np.array([[1, 0], [-1, 0], [0, 1], [0, -1]], dtype=np.int64)


def random_walks(rng: np.random.Generator, n_walkers: int, n_steps: int) -> IntArray:
    """全歩行者の位置を返す. 形は (歩行者, 歩数 0〜n_steps, xy 座標) である."""
    choices = rng.integers(0, len(MOVES), size=(n_walkers, n_steps))
    steps = MOVES[choices]
    start = np.zeros((n_walkers, 1, 2), dtype=np.int64)
    positions: IntArray = np.concatenate([start, np.cumsum(steps, axis=1)], axis=1)
    return positions


def mean_squared_displacement(positions: IntArray) -> FloatArray:
    """歩数ごとの平均二乗変位 (出発点からの距離の 2 乗の、歩行者についての平均) を返す."""
    squared_distance = np.sum(positions.astype(np.float64) ** 2, axis=2)
    msd: FloatArray = squared_distance.mean(axis=0)
    return msd


def main() -> None:
    parser = argparse.ArgumentParser(description='ランダムウォークと拡散')
    parser.add_argument('--save', action='store_true', help='random_walk_diffusion.png に保存する')
    args = parser.parse_args()

    positions = random_walks(np.random.default_rng(SEED), N_WALKERS, N_STEPS)
    msd = mean_squared_displacement(positions)
    steps = np.arange(N_STEPS + 1)
    slope = float(np.sum(steps * msd) / np.sum(steps * steps))  # 原点を通る直線の傾き
    print(f'MSD at n = {N_STEPS}: {msd[-1]:.1f} (theory {N_STEPS}); fitted slope = {slope:.3f} (theory 1)')

    fig, (ax_path, ax_msd) = plt.subplots(1, 2, figsize=(10, 4.5))
    for k in range(5):
        ax_path.plot(positions[k, :, 0], positions[k, :, 1], linewidth=0.8)
    ax_path.plot(0, 0, 'k*', markersize=10, label='start')
    ax_path.set_aspect('equal')
    ax_path.set_xlabel('x')
    ax_path.set_ylabel('y')
    ax_path.set_title(f'5 walkers, {N_STEPS} steps each')
    ax_path.legend(fontsize='small')

    ax_msd.plot(steps, msd, label=f'simulation ({N_WALKERS} walkers)')
    ax_msd.plot(steps, steps, '--', color='gray', label='theory: MSD = n')
    ax_msd.set_xlabel('number of steps n')
    ax_msd.set_ylabel('mean squared displacement')
    ax_msd.set_title('MSD grows linearly with steps')
    ax_msd.legend(fontsize='small')
    ax_msd.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('random_walk_diffusion.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
