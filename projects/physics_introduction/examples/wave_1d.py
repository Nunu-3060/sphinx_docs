"""1 次元波動方程式の数値解 (反射と重ね合わせ).

目的:
    両端を固定した弦を伝わるパルス波を計算し、
    端での反射 (位相の反転) と、2 つの波の重ね合わせを観察する。
扱う物理法則:
    波動方程式 d^2u/dt^2 = c^2 d^2u/dx^2。
数値計算の方法:
    時間・空間ともに 2 次の中心差分 (陽解法)。
    安定に計算するには c dt / dx <= 1 (CFL 条件) が必要である。
実行方法:
    python wave_1d.py           # グラフをウィンドウに表示する
    python wave_1d.py --save    # wave_1d.png に保存する
関連する章:
    第 6 章 振動と波動
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

LENGTH = 1.0  # 弦の長さ [m]
SPEED = 1.0  # 波の速さ [m/s]
NX = 401  # 格子点の数


def gaussian(x: FloatArray, center: float, width: float) -> FloatArray:
    """ガウス関数の形をしたパルス."""
    return np.exp(-((x - center) / width) ** 2)


def solve(u0: FloatArray, v0: FloatArray, dt: float, dx: float, steps: int) -> list[FloatArray]:
    """初期変位 u0 と初期速度 v0 から、各時刻の変位を計算する (両端は固定)."""
    r2 = (SPEED * dt / dx) ** 2
    u_prev = u0.copy()
    # 最初の 1 ステップはテイラー展開で求める
    u = u0 + v0 * dt
    u[1:-1] += 0.5 * r2 * (u0[2:] - 2.0 * u0[1:-1] + u0[:-2])
    u[0] = u[-1] = 0.0
    history = [u_prev.copy(), u.copy()]
    for _ in range(steps - 1):
        u_next = np.zeros_like(u)
        u_next[1:-1] = 2.0 * u[1:-1] - u_prev[1:-1] + r2 * (u[2:] - 2.0 * u[1:-1] + u[:-2])
        u_prev, u = u, u_next
        history.append(u.copy())
    return history


def main() -> None:
    parser = argparse.ArgumentParser(description='1 次元波動方程式の数値解')
    parser.add_argument('--save', action='store_true', help='wave_1d.png に保存する')
    args = parser.parse_args()

    x = np.linspace(0.0, LENGTH, NX)
    dx = float(x[1] - x[0])
    dt = 0.5 * dx / SPEED  # CFL 数 0.5
    steps = int(1.2 / dt)

    # 右向きに進むパルス (u = f(x - ct) となるよう初期速度を与える) と、左向きに進むパルス
    width = 0.04
    u0 = gaussian(x, 0.3, width) + 0.6 * gaussian(x, 0.7, width)
    v0 = (2.0 * SPEED * (x - 0.3) / width**2 * gaussian(x, 0.3, width)
          - 0.6 * 2.0 * SPEED * (x - 0.7) / width**2 * gaussian(x, 0.7, width))
    v0[0] = v0[-1] = 0.0
    history = solve(u0, v0, dt, dx, steps)

    times = (0.0, 0.2, 0.4, 0.6, 0.9, 1.2)
    fig, axes = plt.subplots(len(times), 1, figsize=(7, 8), sharex=True)
    for ax, time in zip(axes, times):
        ax.plot(x, history[round(time / dt)])
        ax.set_ylim(-1.8, 1.8)
        ax.set_ylabel(f't = {time:.1f} s')
        ax.grid(True)
    axes[-1].set_xlabel('x [m]')
    fig.tight_layout()

    if args.save:
        fig.savefig('wave_1d.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
