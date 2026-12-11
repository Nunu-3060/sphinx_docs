"""空気抵抗の有無による放物運動の比較.

目的:
    同じ初速度で投げたボールの軌道を、空気抵抗なしと空気抵抗ありで比べる。
扱う物理法則:
    ニュートンの運動方程式 m dv/dt = F。
    空気抵抗は速さの 2 乗に比例する抗力 F = -(1/2) rho C_d A |v| v とする。
実行方法:
    python projectile.py           # グラフをウィンドウに表示する
    python projectile.py --save    # projectile.png に保存する
関連する章:
    第 5 章 古典力学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy.constants import g
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]

# 野球のボールを想定した値
MASS = 0.145  # 質量 [kg]
RADIUS = 0.0366  # 半径 [m]
DRAG_COEFFICIENT = 0.35  # 抗力係数 (無次元)
AIR_DENSITY = 1.2  # 空気の密度 [kg/m^3]


def drag_constant() -> float:
    """抗力の式 F = k |v| v の比例定数 k [kg/m] を返す."""
    area = np.pi * RADIUS**2
    return float(0.5 * AIR_DENSITY * DRAG_COEFFICIENT * area)


def equations(t: float, state: FloatArray, k: float) -> FloatArray:
    """状態 (x, y, vx, vy) の時間微分を返す.

    k = 0 のときは空気抵抗なしの運動になる。
    """
    _, _, vx, vy = state
    speed = np.hypot(vx, vy)
    ax = -k / MASS * speed * vx
    ay = -g - k / MASS * speed * vy
    return np.array([vx, vy, ax, ay])


def hit_ground(t: float, state: FloatArray) -> float:
    """地面 (y = 0) に達したことを検出するイベント関数."""
    return float(state[1])


hit_ground.terminal = True  # type: ignore[attr-defined]
hit_ground.direction = -1  # type: ignore[attr-defined]


def simulate(speed: float, angle_deg: float, k: float) -> tuple[FloatArray, FloatArray]:
    """初速度の大きさと角度から軌道 (x, y) を計算する."""
    angle = np.radians(angle_deg)
    state0 = np.array([0.0, 0.0, speed * np.cos(angle), speed * np.sin(angle)])
    solution = solve_ivp(
        lambda t, s: equations(t, s, k), (0.0, 30.0), state0, events=hit_ground, max_step=0.01,
    )
    return solution.y[0], solution.y[1]


def main() -> None:
    parser = argparse.ArgumentParser(description='空気抵抗の有無による放物運動の比較')
    parser.add_argument('--save', action='store_true', help='projectile.png に保存する')
    args = parser.parse_args()

    speed = 40.0  # 初速度 [m/s] (時速 144 km)
    k = drag_constant()

    fig, ax = plt.subplots(figsize=(7, 4))
    for angle in (30.0, 45.0, 60.0):
        x0, y0 = simulate(speed, angle, 0.0)
        x1, y1 = simulate(speed, angle, k)
        line, = ax.plot(x0, y0, linestyle='--', label=f'{angle:.0f}° no drag')
        ax.plot(x1, y1, color=line.get_color(), label=f'{angle:.0f}° with drag')
        print(f'angle {angle:4.0f} deg: range without drag {x0[-1]:6.1f} m, with drag {x1[-1]:6.1f} m')

    ax.set_xlabel('x [m]')
    ax.set_ylabel('y [m]')
    ax.set_aspect('equal')
    ax.set_ylim(bottom=0.0)
    ax.grid(True)
    ax.legend(fontsize='small')
    fig.tight_layout()

    if args.save:
        fig.savefig('projectile.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
