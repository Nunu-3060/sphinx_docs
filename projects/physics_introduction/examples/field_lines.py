"""複数の点電荷がつくる電場と電気力線.

目的:
    正と負の点電荷のまわりの電場を計算し、電気力線と等電位線を描く。
扱う物理法則:
    クーロンの法則による点電荷の電場 E = k q r / |r|^3 と重ね合わせの原理。
    電位 phi = k q / |r|。電場は電位の傾きの逆向き (E = -grad phi)。
    ここでは k = 1 の単位で計算する。
実行方法:
    python field_lines.py           # グラフをウィンドウに表示する
    python field_lines.py --save    # field_lines.png に保存する
関連する章:
    第 9 章 電磁気学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

# (電荷, x 座標, y 座標)
CHARGES: list[tuple[float, float, float]] = [
    (+1.0, -1.0, 0.0),
    (-1.0, +1.0, 0.0),
]


def field_and_potential(x: FloatArray, y: FloatArray) -> tuple[FloatArray, FloatArray, FloatArray]:
    """格子点 (x, y) での電場 (Ex, Ey) と電位 phi を返す."""
    ex = np.zeros_like(x)
    ey = np.zeros_like(x)
    phi = np.zeros_like(x)
    for q, qx, qy in CHARGES:
        dx = x - qx
        dy = y - qy
        r = np.hypot(dx, dy)
        r = np.maximum(r, 1e-3)  # 電荷の位置での発散を避ける
        ex += q * dx / r**3
        ey += q * dy / r**3
        phi += q / r
    return ex, ey, phi


def main() -> None:
    parser = argparse.ArgumentParser(description='点電荷の電場と電気力線')
    parser.add_argument('--save', action='store_true', help='field_lines.png に保存する')
    args = parser.parse_args()

    grid = np.linspace(-3.0, 3.0, 301)
    x, y = np.meshgrid(grid, grid)
    ex, ey, phi = field_and_potential(x, y)

    fig, ax = plt.subplots(figsize=(6, 6))
    strength = np.log(np.hypot(ex, ey))
    ax.streamplot(x, y, ex, ey, color=strength, cmap='viridis', density=1.4, linewidth=1.0, arrowsize=1.0)
    levels = np.array([-2.0, -1.0, -0.5, -0.25, 0.0, 0.25, 0.5, 1.0, 2.0])
    ax.contour(x, y, phi, levels=levels, colors='gray', linestyles='dashed', linewidths=0.8)
    for q, qx, qy in CHARGES:
        ax.plot(qx, qy, 'o', markersize=14, color='red' if q > 0 else 'blue')
        ax.text(qx, qy, '+' if q > 0 else '-', color='white', ha='center', va='center', fontsize=14)
    ax.set_xlabel('x')
    ax.set_ylabel('y')
    ax.set_aspect('equal')
    ax.set_title('field lines (solid) and equipotential lines (dashed)')
    fig.tight_layout()

    if args.save:
        fig.savefig('field_lines.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
