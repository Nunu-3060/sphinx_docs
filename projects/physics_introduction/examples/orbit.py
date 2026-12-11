"""万有引力による惑星の軌道と保存則の確認.

目的:
    太陽のまわりを回る惑星の軌道を数値積分で求め、
    力学的エネルギーと角運動量が保存されることを確かめる。
扱う物理法則:
    万有引力の法則 F = -G M m r / |r|^3 とニュートンの運動方程式。
    長さを天文単位 (au)、時間を年で測ると G M = 4 pi^2 になる。
数値積分の方法:
    速度ベルレ法 (エネルギーの誤差が長時間たまりにくい方法)。
実行方法:
    python orbit.py           # グラフをウィンドウに表示する
    python orbit.py --save    # orbit.png に保存する
関連する章:
    第 5 章 古典力学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

GM = 4.0 * np.pi**2  # 太陽の重力定数 [au^3 / year^2]


def acceleration(r: FloatArray) -> FloatArray:
    """位置 r [au] での重力加速度 [au / year^2] を返す."""
    distance = float(np.linalg.norm(r))
    return -GM * r / distance**3


def velocity_verlet(r0: FloatArray, v0: FloatArray, dt: float, steps: int) -> tuple[FloatArray, FloatArray]:
    """速度ベルレ法で運動方程式を解き、各時刻の位置と速度を返す."""
    positions = np.empty((steps + 1, 2))
    velocities = np.empty((steps + 1, 2))
    positions[0], velocities[0] = r0, v0
    a = acceleration(r0)
    for i in range(steps):
        r = positions[i] + velocities[i] * dt + 0.5 * a * dt**2
        a_new = acceleration(r)
        velocities[i + 1] = velocities[i] + 0.5 * (a + a_new) * dt
        positions[i + 1] = r
        a = a_new
    return positions, velocities


def energy(r: FloatArray, v: FloatArray) -> FloatArray:
    """単位質量あたりの力学的エネルギー (運動エネルギー + 位置エネルギー)."""
    return 0.5 * np.sum(v**2, axis=1) - GM / np.linalg.norm(r, axis=1)


def angular_momentum(r: FloatArray, v: FloatArray) -> FloatArray:
    """単位質量あたりの角運動量 (z 成分) r x v."""
    return r[:, 0] * v[:, 1] - r[:, 1] * v[:, 0]


def main() -> None:
    parser = argparse.ArgumentParser(description='万有引力による惑星の軌道')
    parser.add_argument('--save', action='store_true', help='orbit.png に保存する')
    args = parser.parse_args()

    dt = 0.001  # 時間の刻み [year]
    steps = 5000  # 5 年分
    fig, (ax_orbit, ax_error) = plt.subplots(1, 2, figsize=(10, 4.5))

    # 近日点 1 au で、円軌道の速さ 2 pi au/year に対する倍率を変えて投げる
    for factor in (0.8, 1.0, 1.2):
        r0 = np.array([1.0, 0.0])
        v0 = np.array([0.0, 2.0 * np.pi * factor])
        r, v = velocity_verlet(r0, v0, dt, steps)
        e = energy(r, v)
        h = angular_momentum(r, v)
        ax_orbit.plot(r[:, 0], r[:, 1], label=f'v0 = {factor:.1f} x circular')
        t = np.arange(steps + 1) * dt
        ax_error.plot(t, (e - e[0]) / abs(e[0]), label=f'energy ({factor:.1f})')
        print(f'factor {factor:.1f}: max relative change of energy {np.max(np.abs(e - e[0]) / abs(e[0])):.2e}, '
              f'angular momentum {np.max(np.abs(h - h[0]) / abs(h[0])):.2e}')

    ax_orbit.plot(0.0, 0.0, marker='o', color='orange', markersize=10, label='Sun')
    ax_orbit.set_xlabel('x [au]')
    ax_orbit.set_ylabel('y [au]')
    ax_orbit.set_aspect('equal')
    ax_orbit.grid(True)
    ax_orbit.legend(fontsize='small')

    ax_error.set_xlabel('t [year]')
    ax_error.set_ylabel('relative change of energy')
    ax_error.grid(True)
    ax_error.legend(fontsize='small')
    fig.tight_layout()

    if args.save:
        fig.savefig('orbit.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
