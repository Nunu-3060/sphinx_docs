"""ケプラーの第 3 法則.

目的:
    太陽系の 8 惑星の軌道長半径 a と公転周期 T を両対数グラフに描き、
    点が傾き約 1.5 の直線に乗ること (T^2 ∝ a^3、ケプラーの第 3 法則) を確かめる。
方法:
    T = C a^p の両辺の対数をとると log T = p log a + log C という直線になる。
    log a と log T に最小二乗法で直線を当てはめ、傾き p を求める。
    a [au] と T [年] は理科年表などに載っている標準的な値を使う。
実行方法:
    python kepler_third_law.py           # グラフをウィンドウに表示する
    python kepler_third_law.py --save    # kepler_third_law.png に保存する
関連する章:
    第 10 章 物理学、第 14 章 天文学・宇宙科学、第 20 章 科学革命
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

# 惑星名: (軌道長半径 a [au], 公転周期 T [年])
PLANETS: dict[str, tuple[float, float]] = {
    'Mercury': (0.3871, 0.2408),
    'Venus': (0.7233, 0.6152),
    'Earth': (1.0000, 1.0000),
    'Mars': (1.5237, 1.8809),
    'Jupiter': (5.2026, 11.862),
    'Saturn': (9.5549, 29.457),
    'Uranus': (19.218, 84.020),
    'Neptune': (30.110, 164.77),
}


def fit_power_law(a: FloatArray, period: FloatArray) -> tuple[float, float]:
    """period = C a^p を両対数の直線当てはめで求め、(指数 p, 係数 C) を返す."""
    slope, intercept = np.polyfit(np.log10(a), np.log10(period), 1)
    return float(slope), float(10.0**intercept)


def main() -> None:
    parser = argparse.ArgumentParser(description='ケプラーの第 3 法則')
    parser.add_argument('--save', action='store_true', help='kepler_third_law.png に保存する')
    args = parser.parse_args()

    names = list(PLANETS)
    a = np.array([PLANETS[name][0] for name in names])
    period = np.array([PLANETS[name][1] for name in names])
    exponent, coefficient = fit_power_law(a, period)
    print(f'fitted: T = {coefficient:.4f} a^{exponent:.4f}')
    print(f'T^2 / a^3 for each planet: {np.round(period**2 / a**3, 4)}')

    fig, ax = plt.subplots(figsize=(7, 5))
    ax.loglog(a, period, 'o', color='tab:blue')
    for name, x, y in zip(names, a, period):
        ax.annotate(name, (x, y), textcoords='offset points', xytext=(6, -10), fontsize='small')
    a_line = np.logspace(-0.6, 1.6, 100)
    ax.loglog(a_line, coefficient * a_line**exponent, '--', color='gray',
              label=f'fit: T = {coefficient:.3f} a^{exponent:.3f}')
    ax.set_xlabel('semi-major axis a [au]')
    ax.set_ylabel('orbital period T [year]')
    ax.set_title("Kepler's third law (slope 1.5 means T^2 is proportional to a^3)")
    ax.legend()
    ax.grid(True, which='both', alpha=0.4)
    fig.tight_layout()

    if args.save:
        fig.savefig('kepler_third_law.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
