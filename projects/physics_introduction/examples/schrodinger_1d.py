"""1 次元シュレーディンガー方程式の固有状態とトンネル効果.

目的:
    1. 有限の深さの井戸型ポテンシャルに閉じ込められた電子のエネルギー固有値と固有関数を求める。
    2. 高さ V0 の壁 (障壁) に、V0 より低いエネルギーの粒子が当たったときの透過確率を計算する。
扱う物理法則:
    時間に依存しないシュレーディンガー方程式 -(hbar^2 / 2m) psi'' + V psi = E psi。
数値計算の方法:
    2 階微分を中心差分で近似すると、方程式は行列の固有値問題になる。
    scipy.linalg.eigh_tridiagonal で三重対角行列の固有値と固有ベクトルを求める。
実行方法:
    python schrodinger_1d.py           # グラフをウィンドウに表示する
    python schrodinger_1d.py --save    # schrodinger_1d.png に保存する
関連する章:
    第 13 章 量子力学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy.constants import electron_volt, hbar, m_e, nano
from scipy.linalg import eigh_tridiagonal

FloatArray = npt.NDArray[np.float64]

WELL_WIDTH = 1.0 * nano  # 井戸の幅 [m]
WELL_DEPTH = 1.0 * electron_volt  # 井戸の深さ [J]


def bound_states(count: int) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray]:
    """井戸型ポテンシャルの固有状態を低い順に最大 count 個求め、束縛状態 (E < V0) だけを返す.

    戻り値は (位置 [m], ポテンシャル [J], エネルギー [J], 固有関数 (列ごと)) である。
    """
    x = np.linspace(-2.0 * WELL_WIDTH, 2.0 * WELL_WIDTH, 2001)
    dx = float(x[1] - x[0])
    potential = np.where(np.abs(x) < WELL_WIDTH / 2.0, 0.0, WELL_DEPTH)
    kinetic = hbar**2 / (2.0 * m_e * dx**2)
    diagonal = 2.0 * kinetic + potential
    off_diagonal = np.full(x.size - 1, -kinetic)
    energies, vectors = eigh_tridiagonal(diagonal, off_diagonal, select='i', select_range=(0, count - 1))
    vectors /= np.sqrt(dx)  # sum |psi|^2 dx = 1 に正規化する
    bound = energies < WELL_DEPTH  # 井戸より高いエネルギーの状態は束縛されていない
    return x, potential, energies[bound], vectors[:, bound]


def transmission(energy: FloatArray, height: float, width: float) -> FloatArray:
    """長方形の障壁 (高さ height [J]、幅 width [m]) の透過確率 (E < V0 の場合の厳密解)."""
    kappa = np.sqrt(2.0 * m_e * (height - energy)) / hbar
    return 1.0 / (1.0 + height**2 * np.sinh(kappa * width) ** 2 / (4.0 * energy * (height - energy)))


def main() -> None:
    parser = argparse.ArgumentParser(description='1 次元シュレーディンガー方程式')
    parser.add_argument('--save', action='store_true', help='schrodinger_1d.png に保存する')
    args = parser.parse_args()

    fig, (ax_well, ax_tunnel) = plt.subplots(1, 2, figsize=(11, 4.5))

    x, potential, energies, vectors = bound_states(5)
    ax_well.plot(x / nano, potential / electron_volt, color='black', label='V(x)')
    scale = 0.15 / float(np.max(np.abs(vectors)))
    for n, energy in enumerate(energies):
        ev = energy / electron_volt
        print(f'n = {n + 1}: E = {ev:.3f} eV')
        ax_well.axhline(ev, color='gray', linewidth=0.5)
        ax_well.plot(x / nano, ev + scale * vectors[:, n], label=f'n = {n + 1}, E = {ev:.3f} eV')
    ax_well.set_xlabel('x [nm]')
    ax_well.set_ylabel('energy [eV]')
    ax_well.set_title('finite square well (depth 1 eV, width 1 nm)')
    ax_well.legend(fontsize='small', loc='upper right')

    height = 1.0 * electron_volt
    energy = np.linspace(0.01, 0.99, 300) * height
    for width_nm in (0.2, 0.5, 1.0):
        ax_tunnel.semilogy(energy / electron_volt, transmission(energy, height, width_nm * nano),
                           label=f'width {width_nm} nm')
    ax_tunnel.set_xlabel('electron energy [eV]')
    ax_tunnel.set_ylabel('transmission probability')
    ax_tunnel.set_title('tunneling through a 1 eV barrier')
    ax_tunnel.grid(True, which='both')
    ax_tunnel.legend(fontsize='small')
    fig.tight_layout()

    if args.save:
        fig.savefig('schrodinger_1d.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
