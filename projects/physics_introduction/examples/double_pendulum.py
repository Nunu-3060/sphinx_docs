"""二重振り子と初期値鋭敏性.

目的:
    初期角度がわずか 1e-9 rad だけ異なる 2 つの二重振り子を計算し、
    時間とともに運動が大きく食い違っていく (カオス) ことを確かめる。
扱う物理法則:
    ラグランジュの運動方程式から導いた二重振り子の運動方程式。
    2 本の棒の長さと 2 つのおもりの質量はそれぞれ等しいとする。
実行方法:
    python double_pendulum.py           # グラフをウィンドウに表示する
    python double_pendulum.py --save    # double_pendulum.png に保存する
関連する章:
    第 5 章 古典力学、第 19 章 分野横断の物理
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy.constants import g
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]

LENGTH = 1.0  # 棒の長さ [m]


def equations(t: float, state: FloatArray) -> FloatArray:
    """状態 (theta1, theta2, omega1, omega2) の時間微分を返す.

    theta は鉛直下向きからの角度、omega は角速度である。
    """
    th1, th2, w1, w2 = state
    delta = th1 - th2
    ell = LENGTH
    # 質量が等しいとき、運動方程式から質量は消える
    den = ell * (3.0 - np.cos(2.0 * delta))
    dw1 = (-3.0 * g * np.sin(th1) - g * np.sin(th1 - 2.0 * th2)
           - 2.0 * np.sin(delta) * (w2**2 * ell + w1**2 * ell * np.cos(delta))) / den
    dw2 = 2.0 * np.sin(delta) * (2.0 * w1**2 * ell + 2.0 * g * np.cos(th1) + w2**2 * ell * np.cos(delta)) / den
    return np.array([w1, w2, dw1, dw2])


def simulate(theta1: float, theta2: float, t_end: float) -> tuple[FloatArray, FloatArray]:
    """初期角度 (rad) から運動を計算し、時刻と状態を返す."""
    t_eval = np.linspace(0.0, t_end, 6001)
    solution = solve_ivp(equations, (0.0, t_end), np.array([theta1, theta2, 0.0, 0.0]),
                         t_eval=t_eval, rtol=1e-11, atol=1e-11)
    return solution.t, solution.y


def main() -> None:
    parser = argparse.ArgumentParser(description='二重振り子と初期値鋭敏性')
    parser.add_argument('--save', action='store_true', help='double_pendulum.png に保存する')
    args = parser.parse_args()

    t_end = 30.0
    t, a = simulate(np.radians(120.0), np.radians(-10.0), t_end)
    _, b = simulate(np.radians(120.0) + 1e-9, np.radians(-10.0), t_end)

    fig, (ax_angle, ax_diff) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
    ax_angle.plot(t, a[1], label='pendulum A')
    ax_angle.plot(t, b[1], linestyle='--', label='pendulum B (+1e-9 rad)')
    ax_angle.set_ylabel('theta2 [rad]')
    ax_angle.grid(True)
    ax_angle.legend(fontsize='small')

    difference = np.abs(a[1] - b[1]) + 1e-16
    ax_diff.semilogy(t, difference)
    ax_diff.set_xlabel('t [s]')
    ax_diff.set_ylabel('|theta2(A) - theta2(B)| [rad]')
    ax_diff.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('double_pendulum.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
