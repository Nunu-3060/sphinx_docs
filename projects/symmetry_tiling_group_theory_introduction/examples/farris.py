"""複素関数の和で対称な模様を作る（Farris の手法）補助モジュール.

* rosette()          ロゼット（回転・鏡映の対称性）を持つ関数 Σ a z^n conj(z)^m
* wave_sum()         平面波を回転で平均した、壁紙の対称性を持つ関数
* wallpaper()        壁紙群 p3・p4・p4m・p6・p6m の対称性を持つ関数
* hsv_to_rgb()       HSV 色空間の色を RGB に変換する
* domain_color()     複素数の値を色に変換する（偏角を色相、絶対値を明るさに対応させる）
* grid()             描画範囲の点を複素数の配列として用意する
"""

import math
from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

Complex = NDArray[np.complex128]
Floats = NDArray[np.float64]

# ロゼットの項：(係数, n, m) の組で a z^n conj(z)^m を表す
Term = tuple[complex, int, int]


def grid(size: int, extent: float, center: complex = 0.0) -> Complex:
    """中心 center、幅 2 extent の正方形を size × size の画素に分けた点の配列を返す（上が +y）."""
    xs = np.linspace(-extent, extent, size)
    x, y = np.meshgrid(xs, -xs)
    result: Complex = (center + x + 1j * y).astype(np.complex128)
    return result


def rosette(z: Complex, terms: Sequence[Term]) -> Complex:
    """ロゼットの関数 f(z) = Σ a z^n conj(z)^m の値を返す.

    z を ω = e^{2πi/p} 倍すると、項 z^n conj(z)^m は ω^{n-m} 倍になる。
    すべての項で n - m が p の倍数なら f(ωz) = f(z) となり、模様は p 回回転の
    対称性を持つ。さらに (n, m) と (m, n) の係数が等しければ f(conj(z)) = f(z)
    となり、実軸に関する鏡映の対称性も持つ。
    """
    result = np.zeros(z.shape, dtype=np.complex128)
    zc = np.conj(z)
    for a, n, m in terms:
        result += a * z ** n * zc ** m
    return result


def wave_sum(z: Complex, k: tuple[float, float], order: int) -> Complex:
    """波数ベクトル k の平面波 e^{2πi k·x} を、k を 2π/order ずつ回転させて平均した値を返す.

    k が格子の逆格子のベクトルなら、回転させた k も逆格子のベクトルなので、
    結果は格子の平行移動で不変になる。さらに 2π/order の回転で不変になる。
    """
    x, y = z.real, z.imag
    result = np.zeros(z.shape, dtype=np.complex128)
    for j in range(order):
        angle = 2.0 * math.pi * j / order
        kx = k[0] * math.cos(angle) - k[1] * math.sin(angle)
        ky = k[0] * math.sin(angle) + k[1] * math.cos(angle)
        result += np.exp(2j * math.pi * (kx * x + ky * y))
    result /= order
    return result


# 正方格子（基本ベクトル (1, 0), (0, 1)）と六方格子（(1, 0), (1/2, √3/2)）の逆格子の基本ベクトル
SQUARE_DUAL = ((1.0, 0.0), (0.0, 1.0))
HEX_DUAL = ((1.0, -1.0 / math.sqrt(3.0)), (0.0, 2.0 / math.sqrt(3.0)))


def wallpaper(z: Complex, group: str, terms: Sequence[Term]) -> Complex:
    """壁紙群 group（p3、p4、p4m、p6、p6m のいずれか）の対称性を持つ関数の値を返す.

    terms の各項 (a, n, m) は、逆格子のベクトル k = n b1 + m b2 の平面波を回転で
    平均したものに係数 a を掛けた項を表す。p4m と p6m では、鏡映した波数ベクトル
    の項も同じ係数で加えて、鏡映の対称性を持たせる。
    """
    table = {"p3": (HEX_DUAL, 3, False), "p4": (SQUARE_DUAL, 4, False), "p4m": (SQUARE_DUAL, 4, True),
             "p6": (HEX_DUAL, 6, False), "p6m": (HEX_DUAL, 6, True)}
    (b1, b2), order, mirror = table[group]
    result = np.zeros(z.shape, dtype=np.complex128)
    for a, n, m in terms:
        k = (n * b1[0] + m * b2[0], n * b1[1] + m * b2[1])
        result += a * wave_sum(z, k, order)
        if mirror:
            # x 軸に関する鏡映 (x, y) → (x, -y) で移した波数ベクトルの項を加える
            result += a * wave_sum(z, (k[0], -k[1]), order)
    return result


def hsv_to_rgb(h: Floats, s: Floats, v: Floats) -> Floats:
    """HSV 色空間の配列（各成分 0〜1）を RGB に変換する."""
    i = np.floor(h * 6.0).astype(int) % 6
    f = h * 6.0 - np.floor(h * 6.0)
    p_ = v * (1.0 - s)
    q_ = v * (1.0 - f * s)
    t_ = v * (1.0 - (1.0 - f) * s)
    choices_r = [v, q_, p_, p_, t_, v]
    choices_g = [t_, v, v, q_, p_, p_]
    choices_b = [p_, p_, t_, v, v, q_]
    r = np.choose(i, choices_r)
    g = np.choose(i, choices_g)
    b = np.choose(i, choices_b)
    return np.stack([r, g, b], axis=-1)


def domain_color(w: Complex, saturation: float = 0.85) -> Floats:
    """複素数の配列 w を RGB 画像（値は 0〜1）に変換する.

    偏角を色相に、絶対値を明るさに対応させる（絶対値が 0 に近いほど暗く、
    大きいほど明るい）。
    """
    hue = (np.angle(w) / (2.0 * math.pi)) % 1.0
    modulus = np.abs(w)
    value = 0.15 + 0.85 * (modulus / (1.0 + modulus)) ** 0.7
    sat = np.full(w.shape, saturation)
    return hsv_to_rgb(hue, sat, value)


def main() -> None:
    """5 回回転の対称性を確かめる：f(ωz) と f(z) の差の最大値を表示する."""
    terms: list[Term] = [(1.0, 1, 1), (0.6, 5, 0), (0.4j, 0, 5), (0.3, 6, 1)]
    z = grid(200, 1.5)
    omega = complex(math.cos(2.0 * math.pi / 5.0), math.sin(2.0 * math.pi / 5.0))
    difference = np.max(np.abs(rosette(omega * z, terms) - rosette(z, terms)))
    print(f"5 回回転での差の最大値: {difference:.2e}")
    w = wallpaper(z, "p4", [(1.0, 1, 0), (0.5, 1, 1)])
    shifted = wallpaper(z + 1.0, "p4", [(1.0, 1, 0), (0.5, 1, 1)])
    rotated = wallpaper(1j * z, "p4", [(1.0, 1, 0), (0.5, 1, 1)])
    print(f"p4：平行移動での差 {np.max(np.abs(shifted - w)):.2e}、90° 回転での差 {np.max(np.abs(rotated - w)):.2e}")


if __name__ == "__main__":
    main()
