"""倍精度浮動小数点数のビット列（符号部・指数部・仮数部）を調べる."""

from __future__ import annotations

import struct

import numpy as np
import numpy.typing as npt


def float_bits(x: float) -> tuple[str, str, str]:
    """倍精度浮動小数点数のビット列を符号部・指数部・仮数部に分けて返す.

    Args:
        x: 調べる数。

    Returns:
        (符号部 1 ビット, 指数部 11 ビット, 仮数部 52 ビット) の 0/1 の文字列。
    """
    (n,) = struct.unpack(">Q", struct.pack(">d", x))  # 64 ビットの整数として読み直す
    bits = f"{n:064b}"
    return bits[0], bits[1:12], bits[12:]


def decode(x: float) -> str:
    """ビット列から数の種類と値の式を求めて文字列で返す.

    Args:
        x: 調べる数。

    Returns:
        「正規化数: (-1)^s * 1.f * 2^(e-1023)」の形の説明。
    """
    s, e, f = float_bits(x)
    exponent = int(e, 2)
    fraction = int(f, 2)
    sign = "-" if s == "1" else "+"
    if exponent == 2047:
        return "NaN" if fraction else f"{sign}無限大"
    if exponent == 0:
        if fraction == 0:
            return f"{sign}0"
        return f"非正規化数 {sign}0.f * 2^-1022 (f = {fraction / 2**52:.6f})"
    return f"正規化数 {sign}1.f * 2^{exponent - 1023} (1.f = {1 + fraction / 2**52:.17f})"


def toy_float_numbers(p: int, e_min: int, e_max: int) -> npt.NDArray[np.float64]:
    """仮数部が p ビットの小さな 2 進浮動小数点数の体系の正の数をすべて列挙する.

    正規化数 1.b_1...b_{p-1} * 2^e（e_min <= e <= e_max）と、
    非正規化数 0.b_1...b_{p-1} * 2^e_min を返す（図で数直線上の分布を描くため）。

    Args:
        p: 仮数部の桁数（ケチ表現の 1 を含む）。
        e_min: 指数の最小値。
        e_max: 指数の最大値。

    Returns:
        正の浮動小数点数を小さい順に並べた配列。
    """
    m = np.arange(2 ** (p - 1))  # 小数部 b_1...b_{p-1} の整数表現
    values = [m / 2 ** (p - 1) * 2.0**e_min]  # 非正規化数（0 を含む）
    for e in range(e_min, e_max + 1):
        values.append((1 + m / 2 ** (p - 1)) * 2.0**e)
    return np.unique(np.concatenate(values)[1:])  # 0 を除く


def main() -> None:
    """代表的な数のビット列と、倍精度・単精度の主な定数を表示する."""
    print("倍精度のビット列（符号 | 指数部 11 ビット | 仮数部 52 ビットの先頭 12 ビット...）")
    for x in [1.0, -2.5, 0.1, 1e-310, float("inf"), float("nan")]:
        s, e, f = float_bits(x)
        print(f"{x!r:>8s}: {s} | {e} | {f[:12]}...  {decode(x)}")
    print()
    # np.finfo の属性名で表示する（表示の桁をそろえるため英字の見出しにする）
    f64, f32 = np.finfo(np.float64), np.finfo(np.float32)
    print(f"{'attribute':<24s} {'float64':>12s} {'float32':>12s}")
    print(f"{'nmant + 1 (p)':<24s} {f64.nmant + 1:12d} {f32.nmant + 1:12d}")
    print(f"{'eps':<24s} {f64.eps:12.4e} {float(f32.eps):12.4e}")
    print(f"{'max':<24s} {f64.max:12.4e} {float(f32.max):12.4e}")
    print(f"{'smallest_normal':<24s} {f64.smallest_normal:12.4e} {float(f32.smallest_normal):12.4e}")
    print(f"{'smallest_subnormal':<24s} {f64.smallest_subnormal:12.4e} {float(f32.smallest_subnormal):12.4e}")
    print(f"{'precision':<24s} {f64.precision:12d} {f32.precision:12d}")
    print()
    print(f"0.1 + 0.2 == 0.3 -> {0.1 + 0.2 == 0.3}")
    print(f"0.1 + 0.2 = {0.1 + 0.2:.17f}")
    print(f"0.3       = {0.3:.17f}")


if __name__ == "__main__":
    main()
