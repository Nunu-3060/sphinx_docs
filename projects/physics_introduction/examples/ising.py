"""2 次元イジング模型のモンテカルロ法 (メトロポリス法).

目的:
    格子上に並んだ小さな磁石 (スピン) の集まりを計算し、
    ある温度 (臨界温度) を境に、磁化がほぼ 0 の状態から自発的に磁化した状態へ変わる (相転移) ことを確かめる。
扱う物理法則:
    エネルギー E = -J sum s_i s_j (隣り合うスピンの組の和、s = +1 または -1)。
    温度 T での状態の出現確率はボルツマン因子 exp(-E / kT) に比例する。
    J = k = 1 の単位で、厳密解の臨界温度は Tc = 2 / ln(1 + sqrt(2)) = 2.269 である。
実行方法:
    python ising.py           # グラフをウィンドウに表示する
    python ising.py --save    # ising.png に保存する
    (計算に数十秒かかる)
関連する章:
    第 14 章 統計力学、第 16 章 物性物理
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

IntArray = npt.NDArray[np.int64]
FloatArray = npt.NDArray[np.float64]

SIZE = 32  # 格子の一辺
TC = 2.0 / np.log(1.0 + np.sqrt(2.0))  # 厳密解の臨界温度


def sweep(spins: IntArray, temperature: float, rng: np.random.Generator) -> None:
    """全スピンを市松模様の 2 グループに分け、メトロポリス法で 1 回ずつ更新する.

    同じ色のマスどうしは隣り合わないので、グループ内はまとめて更新できる。
    """
    i, j = np.indices(spins.shape)
    for parity in (0, 1):
        mask = (i + j) % 2 == parity
        neighbors = (np.roll(spins, 1, 0) + np.roll(spins, -1, 0)
                     + np.roll(spins, 1, 1) + np.roll(spins, -1, 1))
        delta_e = 2.0 * spins * neighbors  # 反転したときのエネルギー変化
        accept = rng.random(spins.shape) < np.exp(-delta_e / temperature)
        spins[mask & accept] *= -1


def magnetization(temperature: float, rng: np.random.Generator,
                  equilibrate: int = 500, measure: int = 1000) -> float:
    """温度 T でのスピン 1 個あたりの磁化の絶対値の平均を返す."""
    spins = np.ones((SIZE, SIZE), dtype=np.int64)
    for _ in range(equilibrate):
        sweep(spins, temperature, rng)
    total = 0.0
    for _ in range(measure):
        sweep(spins, temperature, rng)
        total += abs(float(spins.mean()))
    return total / measure


def onsager(temperature: FloatArray) -> FloatArray:
    """無限に大きな格子での厳密な自発磁化 (オンサーガー・ヤンの解)."""
    result = np.zeros_like(temperature)
    below = temperature < TC
    result[below] = (1.0 - np.sinh(2.0 / temperature[below]) ** -4) ** 0.125
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description='2 次元イジング模型')
    parser.add_argument('--save', action='store_true', help='ising.png に保存する')
    args = parser.parse_args()

    rng = np.random.default_rng(0)
    temperatures = np.linspace(1.5, 3.5, 17)
    values = [magnetization(float(t), rng) for t in temperatures]

    fig, ax = plt.subplots(figsize=(7, 4))
    fine = np.linspace(1.5, 3.5, 400)
    ax.plot(fine, onsager(fine), label='exact (infinite lattice)')
    ax.plot(temperatures, values, 'o', label=f'Monte Carlo ({SIZE} x {SIZE})')
    ax.axvline(TC, color='gray', linestyle=':', label=f'Tc = {TC:.3f}')
    ax.set_xlabel('temperature T (J / k)')
    ax.set_ylabel('magnetization |m|')
    ax.grid(True)
    ax.legend(fontsize='small')
    fig.tight_layout()

    if args.save:
        fig.savefig('ising.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
