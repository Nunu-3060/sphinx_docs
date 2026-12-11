"""ロトカ＝ヴォルテラ方程式 (捕食者と被食者).

目的:
    被食者 (例: ウサギ) と捕食者 (例: キツネ) の個体数が、
    少しずれながら周期的に増減をくり返すことを確かめる。
方法:
    被食者の数を x、捕食者の数を y として、ロトカ＝ヴォルテラ方程式
    dx/dt = alpha x - beta x y、dy/dt = delta x y - gamma y を
    scipy.integrate.solve_ivp で数値的に解く。
実行方法:
    python lotka_volterra.py           # グラフをウィンドウに表示する
    python lotka_volterra.py --save    # lotka_volterra.png に保存する
関連する章:
    第 12 章 生物学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]

ALPHA = 1.0  # 被食者の増加率
BETA = 0.1  # 捕食による被食者の減少の係数
DELTA = 0.075  # 捕食による捕食者の増加の係数
GAMMA = 1.5  # 捕食者の死亡率


def derivative(t: float, state: FloatArray) -> FloatArray:
    """個体数 (被食者 x, 捕食者 y) の時間微分を返す."""
    x, y = state
    dx = ALPHA * x - BETA * x * y
    dy = DELTA * x * y - GAMMA * y
    return np.array([dx, dy])


def simulate(x0: float, y0: float, t_end: float) -> tuple[FloatArray, FloatArray]:
    """初期の個体数から計算し、時刻と個体数 (2 行の配列: x, y) を返す."""
    t_eval = np.linspace(0.0, t_end, 2001)
    solution = solve_ivp(derivative, (0.0, t_end), np.array([x0, y0]),
                         t_eval=t_eval, rtol=1e-9, atol=1e-9)
    return solution.t, solution.y


def main() -> None:
    parser = argparse.ArgumentParser(description='ロトカ＝ヴォルテラ方程式')
    parser.add_argument('--save', action='store_true', help='lotka_volterra.png に保存する')
    args = parser.parse_args()

    x_eq, y_eq = GAMMA / DELTA, ALPHA / BETA  # 平衡点 (個体数が変化しない点)
    t, (x, y) = simulate(10.0, 5.0, 30.0)
    print(f'equilibrium: prey = {x_eq:.1f}, predator = {y_eq:.1f}')
    print(f'prey: min = {x.min():.1f}, max = {x.max():.1f}; predator: min = {y.min():.1f}, max = {y.max():.1f}')

    fig, (ax_time, ax_phase) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={'width_ratios': [3, 2]})
    ax_time.plot(t, x, label='prey x')
    ax_time.plot(t, y, label='predator y')
    ax_time.set_xlabel('time')
    ax_time.set_ylabel('population')
    ax_time.set_title('Time series')
    ax_time.legend(fontsize='small')
    ax_time.grid(True)

    # 初期値が違うと、平衡点を囲む別の閉じた曲線を描く
    for x0, y0 in ((10.0, 5.0), (14.0, 10.0), (17.0, 10.0)):
        _, (xs, ys) = simulate(x0, y0, 15.0)
        ax_phase.plot(xs, ys, label=f'start ({x0:.0f}, {y0:.0f})')
    ax_phase.plot(x_eq, y_eq, 'k+', markersize=10, label='equilibrium')
    ax_phase.set_xlabel('prey x')
    ax_phase.set_ylabel('predator y')
    ax_phase.set_title('Phase plane')
    ax_phase.set_ylim(0.0, 30.0)  # 凡例が曲線に重ならないように上を空ける
    ax_phase.legend(fontsize='small', loc='upper right', ncol=2)
    ax_phase.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('lotka_volterra.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
