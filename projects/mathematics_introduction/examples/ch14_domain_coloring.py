"""複素関数を定義域彩色で描く.

目的:
    複素関数 w = f(z) は入力も出力も 2 次元なので、普通のグラフでは描けない。
    定義域の各点 z を f(z) の偏角に応じた色相で塗り、絶対値に応じた明暗の縞を付けることで、零点と極を見る。
方法:
    f(z) = (z^2 - 1)(z - 2 - i)^2 / (z^2 + 2 + 2i) を格子点で計算し、偏角を色相、log|f| の小数部分を明度にして
    matplotlib.colors.hsv_to_rgb で RGB に変換する。零点のまわりでは色相が反時計回りに一周し、極のまわりでは逆回りに一周する。
実行方法:
    python ch14_domain_coloring.py          # 図をウィンドウに表示する
    python ch14_domain_coloring.py --save   # 図を ch14_domain_coloring.png に保存する
関連する章:
    第 14 章 複素解析
"""

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.colors import hsv_to_rgb

from plot_utils import parse_save_flag, show_or_save

ComplexArray = npt.NDArray[np.complex128]
FloatArray = npt.NDArray[np.float64]


def f(z: ComplexArray) -> ComplexArray:
    """描く複素関数 (z^2 - 1)(z - 2 - i)^2 / (z^2 + 2 + 2i)."""
    return (z ** 2 - 1) * (z - 2 - 1j) ** 2 / (z ** 2 + 2 + 2j)


def domain_coloring(w: ComplexArray) -> FloatArray:
    """複素数の配列を、偏角を色相、log|w| の縞を明度とする RGB 画像に変換する."""
    hue = (np.angle(w) / (2 * np.pi)) % 1.0
    log_abs = np.log2(np.abs(w) + 1e-300)
    stripes = log_abs - np.floor(log_abs)  # |w| が 2 倍になるごとに 0 から 1 へ増える
    value = 0.6 + 0.4 * stripes
    saturation = np.full_like(hue, 0.9)
    rgb: FloatArray = hsv_to_rgb(np.stack([hue, saturation, value], axis=-1))
    return rgb


def main() -> None:
    save = parse_save_flag('複素関数を定義域彩色で描く')
    zeros = np.array([1, -1, 2 + 1j])
    poles = np.roots([1, 0, 2 + 2j])
    print('零点:', ', '.join(f'{z:.3f}' for z in zeros), '(2+i は 2 位の零点)')
    print('極  :', ', '.join(f'{p:.3f}' for p in poles))

    re = np.linspace(-3, 3, 900)
    im = np.linspace(-3, 3, 900)
    x, y = np.meshgrid(re, im)
    with np.errstate(divide='ignore', invalid='ignore'):
        w = f(x + 1j * y)
    image = domain_coloring(w)

    fig, ax = plt.subplots(figsize=(7, 6.4))
    ax.imshow(image, extent=(-3, 3, -3, 3), origin='lower')
    ax.plot(zeros.real, zeros.imag, 'o', color='white', markeredgecolor='black', ms=8, label='零点')
    ax.plot(poles.real, poles.imag, 'x', color='black', ms=10, mew=2.5, label='極')
    ax.set_xlabel(r'$\mathrm{Re}\, z$')
    ax.set_ylabel(r'$\mathrm{Im}\, z$')
    ax.set_title(r'$f(z) = (z^2 - 1)(z - 2 - i)^2 / (z^2 + 2 + 2i)$ の定義域彩色')
    ax.legend(loc='lower left')
    fig.tight_layout()
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
