"""2 次元の気体分子の衝突とマクスウェル分布への緩和.

目的:
    はじめは全員が同じ速さで動いている気体分子が、互いに弾性衝突を繰り返すうちに、
    速さの分布が 2 次元のマクスウェル–ボルツマン分布に近づくことを確かめる。
扱う物理法則:
    弾性衝突での運動量保存とエネルギー保存。
    2 次元の速さの分布 f(v) = (m v / kT) exp(-m v^2 / 2kT)。
    ここで kT は 1 分子あたりの平均運動エネルギーに等しい (2 次元の等分配則)。
単純化:
    分子は同じ大きさの円板とし、壁では鏡のように反射させる。
    衝突は「時間刻みごとに重なっている組を調べる」簡易な方法で判定する。
実行方法:
    python ideal_gas.py           # グラフをウィンドウに表示する
    python ideal_gas.py --save    # ideal_gas.png に保存する
関連する章:
    第 14 章 統計力学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

N = 400  # 分子の数
BOX = 1.0  # 箱の一辺の長さ (無次元)
RADIUS = 0.008  # 分子の半径
SPEED0 = 1.0  # 初期の速さ (全分子共通)
DT = 0.002  # 時間刻み
CELLS = int(BOX / (2.0 * RADIUS))  # 近傍探索の格子の数 (一辺あたり)


def initial_state(rng: np.random.Generator) -> tuple[FloatArray, FloatArray]:
    """格子状に並べた位置と、向きだけがランダムな速度を返す."""
    side = int(np.ceil(np.sqrt(N)))
    grid = (np.arange(side) + 0.5) * BOX / side
    xx, yy = np.meshgrid(grid, grid)
    positions = np.column_stack([xx.ravel(), yy.ravel()])[:N]
    angles = rng.uniform(0.0, 2.0 * np.pi, N)
    velocities = SPEED0 * np.column_stack([np.cos(angles), np.sin(angles)])
    return positions, velocities


def collide(positions: FloatArray, velocities: FloatArray) -> None:
    """重なっていて互いに近づいている分子の組を弾性衝突させる (配列をその場で更新する)."""
    cell = np.minimum((positions / BOX * CELLS).astype(int), CELLS - 1)
    buckets: dict[tuple[int, int], list[int]] = {}
    for index, (cx, cy) in enumerate(cell):
        buckets.setdefault((int(cx), int(cy)), []).append(index)
    for (cx, cy), members in buckets.items():
        # 自分のセルと隣接セルの分子を候補にする
        candidates = [j for dx in (-1, 0, 1) for dy in (-1, 0, 1) for j in buckets.get((cx + dx, cy + dy), [])]
        for i in members:
            for j in candidates:
                if j <= i:
                    continue
                d = positions[i] - positions[j]
                distance2 = float(d @ d)
                if distance2 >= (2.0 * RADIUS) ** 2 or distance2 == 0.0:
                    continue
                relative = velocities[i] - velocities[j]
                approach = float(relative @ d)
                if approach >= 0.0:
                    continue  # すでに離れつつある
                # 中心を結ぶ方向の速度成分を交換する (質量が等しい弾性衝突)
                change = approach / distance2 * d
                velocities[i] -= change
                velocities[j] += change


def step(positions: FloatArray, velocities: FloatArray) -> None:
    """1 ステップ分、分子を動かして壁と分子同士の衝突を処理する."""
    positions += velocities * DT
    for axis in (0, 1):
        low = positions[:, axis] < RADIUS
        high = positions[:, axis] > BOX - RADIUS
        velocities[low, axis] = np.abs(velocities[low, axis])
        velocities[high, axis] = -np.abs(velocities[high, axis])
    collide(positions, velocities)


def maxwell_2d(v: FloatArray, mean_energy: float) -> FloatArray:
    """2 次元のマクスウェル–ボルツマン分布 (質量 m = 1)."""
    kt = mean_energy
    return v / kt * np.exp(-v**2 / (2.0 * kt))


def main() -> None:
    parser = argparse.ArgumentParser(description='2 次元の気体分子の衝突とマクスウェル分布')
    parser.add_argument('--save', action='store_true', help='ideal_gas.png に保存する')
    args = parser.parse_args()

    rng = np.random.default_rng(1)
    positions, velocities = initial_state(rng)
    energy0 = 0.5 * float(np.sum(velocities**2))

    fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
    checkpoints = (0, 100, 1500)
    v = np.linspace(0.0, 3.5, 200)
    done = 0
    for ax, target in zip(axes, checkpoints):
        while done < target:
            step(positions, velocities)
            done += 1
        speeds = np.linalg.norm(velocities, axis=1)
        ax.hist(speeds, bins=30, range=(0.0, 3.5), density=True, alpha=0.7, label='simulation')
        ax.plot(v, maxwell_2d(v, energy0 / N), label='Maxwell-Boltzmann')
        ax.set_title(f'step {target}')
        ax.set_xlabel('speed')
        ax.grid(True)
    axes[0].set_ylabel('probability density')
    axes[-1].legend(fontsize='small')
    fig.tight_layout()
    energy = 0.5 * float(np.sum(velocities**2))
    print(f'total kinetic energy: initial {energy0:.4f}, final {energy:.4f}')

    if args.save:
        fig.savefig('ideal_gas.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
