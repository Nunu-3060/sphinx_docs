"""ローレンツ因子と GPS 衛星の時計の補正量.

目的:
    1. 速さ v とローレンツ因子 gamma = 1 / sqrt(1 - v^2 / c^2) の関係をグラフにする。
    2. GPS 衛星に載せた時計が、地上の時計に比べて 1 日あたりどれだけずれるかを、
       特殊相対性理論 (速さによる遅れ) と一般相対性理論 (重力による進み) から見積もる。
扱う物理法則:
    特殊相対性理論: 動く時計は 1 - v^2 / (2 c^2) の割合で遅れる (v << c の近似)。
    一般相対性理論: 重力ポテンシャル phi の場所の時計は 1 + phi / c^2 の割合で進み方が変わる。
単純化:
    地球の自転と軌道の離心率は無視し、衛星は円軌道を回るとする。
実行方法:
    python time_dilation.py           # グラフをウィンドウに表示する
    python time_dilation.py --save    # time_dilation.png に保存する
関連する章:
    第 11 章 特殊相対性理論、第 12 章 一般相対性理論
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
from scipy.constants import G, c

EARTH_MASS = 5.972e24  # 地球の質量 [kg]
EARTH_RADIUS = 6.371e6  # 地球の半径 [m]
GPS_ORBIT_RADIUS = 2.6561e7  # GPS 衛星の軌道半径 [m] (高度約 20,200 km)
SECONDS_PER_DAY = 86400.0


def gps_clock_offsets() -> tuple[float, float]:
    """GPS 衛星の時計の 1 日あたりのずれ [s] を (特殊相対論, 一般相対論) の順に返す.

    正の値は衛星の時計が地上より進むことを表す。
    """
    gm = G * EARTH_MASS
    speed = np.sqrt(gm / GPS_ORBIT_RADIUS)  # 円軌道の速さ
    special = -speed**2 / (2.0 * c**2) * SECONDS_PER_DAY
    general = (gm / EARTH_RADIUS - gm / GPS_ORBIT_RADIUS) / c**2 * SECONDS_PER_DAY
    return float(special), float(general)


def main() -> None:
    parser = argparse.ArgumentParser(description='ローレンツ因子と GPS 衛星の時計の補正量')
    parser.add_argument('--save', action='store_true', help='time_dilation.png に保存する')
    args = parser.parse_args()

    special, general = gps_clock_offsets()
    print(f'special relativity: {special * 1e6:+.1f} us/day')
    print(f'general relativity: {general * 1e6:+.1f} us/day')
    print(f'total             : {(special + general) * 1e6:+.1f} us/day')
    print(f'position error if not corrected: about {(special + general) * c / 1e3:.0f} km/day')

    beta = np.linspace(0.0, 0.999, 1000)
    gamma = 1.0 / np.sqrt(1.0 - beta**2)
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(beta, gamma)
    ax.set_xlabel('v / c')
    ax.set_ylabel('Lorentz factor gamma')
    ax.set_ylim(0.0, 10.0)
    ax.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('time_dilation.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
