"""1 次元熱伝導方程式.

目的:
    中央だけを熱した金属棒の温度が、時間とともに広がりながら平らになっていく様子を計算する。
扱う物理法則:
    熱伝導方程式 dT/dt = alpha d^2T/dx^2 (alpha は熱拡散率)。
    両端は 20 °C に保たれているとする。
数値計算の方法:
    時間は前進差分、空間は中心差分 (陽解法)。
    安定に計算するには alpha dt / dx^2 <= 1/2 が必要である。
実行方法:
    python heat_diffusion.py           # グラフをウィンドウに表示する
    python heat_diffusion.py --save    # heat_diffusion.png に保存する
関連する章:
    第 7 章 連続体力学と流体力学、第 8 章 熱力学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

LENGTH = 0.5  # 棒の長さ [m]
ALPHA = 1.1e-4  # 銅の熱拡散率 [m^2/s]
NX = 101  # 格子点の数
ROOM_TEMPERATURE = 20.0  # 両端の温度 [°C]


def step(temperature: FloatArray, r: float) -> FloatArray:
    """1 ステップ分の時間発展を計算する (r = alpha dt / dx^2)."""
    new = temperature.copy()
    new[1:-1] += r * (temperature[2:] - 2.0 * temperature[1:-1] + temperature[:-2])
    return new


def main() -> None:
    parser = argparse.ArgumentParser(description='1 次元熱伝導方程式')
    parser.add_argument('--save', action='store_true', help='heat_diffusion.png に保存する')
    args = parser.parse_args()

    x = np.linspace(0.0, LENGTH, NX)
    dx = float(x[1] - x[0])
    dt = 0.4 * dx**2 / ALPHA  # 安定条件を満たすように選ぶ
    r = ALPHA * dt / dx**2

    temperature = np.full(NX, ROOM_TEMPERATURE)
    temperature[np.abs(x - LENGTH / 2) < 0.05] = 100.0  # 中央 10 cm を 100 °C にする

    snapshots = (0.0, 10.0, 60.0, 300.0, 1000.0)  # 表示する時刻 [s]
    fig, ax = plt.subplots(figsize=(7, 4))
    time = 0.0
    for target in snapshots:
        while time < target:
            temperature = step(temperature, r)
            time += dt
        ax.plot(x * 100.0, temperature, label=f't = {target:.0f} s')
        print(f't = {target:6.0f} s: total heat (relative) {np.sum(temperature - ROOM_TEMPERATURE) * dx:.4f}')

    ax.set_xlabel('x [cm]')
    ax.set_ylabel('temperature [°C]')
    ax.grid(True)
    ax.legend(fontsize='small')
    fig.tight_layout()

    if args.save:
        fig.savefig('heat_diffusion.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
