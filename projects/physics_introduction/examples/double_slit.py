"""二重スリットの干渉縞 (光と電子).

目的:
    1. 2 つのスリットを通った波が重なってできる干渉縞の強度分布を計算する。
    2. 電子を 1 個ずつ送ると、到達点はばらばらだが、数が増えるにつれて
       干渉縞と同じ分布が浮かび上がる様子をシミュレーションする。
扱う物理法則:
    フラウンホーファー回折の近似での強度
        I(theta) = cos^2(pi d sin(theta) / lambda) * sinc^2(a sin(theta) / lambda)
    d はスリットの間隔、a はスリットの幅、lambda は波長。
    量子力学では、この強度が電子の到達位置の確率密度 (ボルンの規則) になる。
実行方法:
    python double_slit.py           # グラフをウィンドウに表示する
    python double_slit.py --save    # double_slit.png に保存する
関連する章:
    第 10 章 光学、第 13 章 量子力学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

WAVELENGTH = 500e-9  # 波長 [m] (緑色の光)
SLIT_DISTANCE = 50e-6  # スリットの間隔 [m]
SLIT_WIDTH = 10e-6  # スリットの幅 [m]
SCREEN_DISTANCE = 1.0  # スリットからスクリーンまでの距離 [m]


def intensity(x: FloatArray) -> FloatArray:
    """スクリーン上の位置 x [m] での相対強度 (中央を 1 とする)."""
    sin_theta = x / np.hypot(x, SCREEN_DISTANCE)
    interference = np.cos(np.pi * SLIT_DISTANCE * sin_theta / WAVELENGTH) ** 2
    diffraction = np.sinc(SLIT_WIDTH * sin_theta / WAVELENGTH) ** 2  # np.sinc(u) = sin(pi u) / (pi u)
    return interference * diffraction


def sample_hits(count: int, x: FloatArray, rng: np.random.Generator) -> FloatArray:
    """強度分布を確率密度とみなし、粒子の到達位置を count 個サンプリングする."""
    probability = intensity(x)
    probability /= probability.sum()
    return rng.choice(x, size=count, p=probability)


def main() -> None:
    parser = argparse.ArgumentParser(description='二重スリットの干渉縞')
    parser.add_argument('--save', action='store_true', help='double_slit.png に保存する')
    args = parser.parse_args()

    x = np.linspace(-0.06, 0.06, 4001)
    rng = np.random.default_rng(3)
    counts = (20, 200, 5000)

    fig, axes = plt.subplots(len(counts) + 1, 1, figsize=(8, 8), sharex=True)
    axes[0].plot(x * 1e3, intensity(x))
    axes[0].set_ylabel('intensity')
    axes[0].set_title(f'lambda = {WAVELENGTH * 1e9:.0f} nm, d = {SLIT_DISTANCE * 1e6:.0f} um, '
                      f'a = {SLIT_WIDTH * 1e6:.0f} um')
    for ax, count in zip(axes[1:], counts):
        hits = sample_hits(count, x, rng)
        ax.scatter(hits * 1e3, rng.uniform(0.0, 1.0, count), s=2, color='black')
        ax.set_yticks([])
        ax.set_ylabel(f'{count} particles')
    axes[-1].set_xlabel('position on screen [mm]')
    fig.tight_layout()
    print(f'fringe spacing L lambda / d = {SCREEN_DISTANCE * WAVELENGTH / SLIT_DISTANCE * 1e3:.1f} mm')

    if args.save:
        fig.savefig('double_slit.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
