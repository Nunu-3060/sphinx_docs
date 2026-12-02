"""計算機イプシロンを求め、丸めの相対誤差が単位丸め誤差以下であることを確かめる."""

from __future__ import annotations

from decimal import Decimal
from fractions import Fraction

import numpy as np


def machine_epsilon() -> float:
    """1 + eps > 1 となる 2 のべき乗の eps のうち最小のもの（計算機イプシロン）を求める.

    Returns:
        倍精度の計算機イプシロン（2^-52）。
    """
    eps = 1.0
    while 1.0 + eps / 2 > 1.0:  # eps / 2 を足しても 1 より大きければ、さらに半分にする
        eps /= 2
    return eps


def machine_epsilon_float32() -> float:
    """単精度（float32）の計算機イプシロンを同じ方法で求める.

    Returns:
        単精度の計算機イプシロン（2^-23）。
    """
    one = np.float32(1.0)
    eps = np.float32(1.0)
    while one + eps / np.float32(2) > one:  # すべて float32 で計算する
        eps = eps / np.float32(2)
    return float(eps)


def rounding_error(x: Fraction) -> Fraction:
    """有理数 x を倍精度に丸めたときの相対誤差 (fl(x) - x) / x を厳密に計算する.

    Args:
        x: 0 でない有理数。

    Returns:
        相対誤差（有理数）。
    """
    fl_x = Fraction(float(x))  # float(x) は x に最も近い倍精度の数。Fraction で厳密な値に戻す
    return (fl_x - x) / x


def main() -> None:
    """計算機イプシロン、数の間隔、丸めの相対誤差を表示する."""
    eps = machine_epsilon()
    print(f"ループで求めた eps (float64) = {eps:.6e} = 2^{np.log2(eps):.0f}")
    print(f"np.finfo(float).eps          = {np.finfo(float).eps:.6e}")
    eps32 = machine_epsilon_float32()
    print(f"ループで求めた eps (float32) = {eps32:.6e} = 2^{np.log2(eps32):.0f}")
    u = eps / 2
    print(f"単位丸め誤差 u = eps / 2     = {u:.6e}")
    print(f"1 + u   == 1 -> {1.0 + u == 1.0}（ちょうど中間なので偶数側の 1 に丸める）")
    print(f"1 + 2u  == 1 -> {1.0 + 2 * u == 1.0}")
    print()
    print("数 x と、x の次に大きい浮動小数点数との間隔 np.spacing(x)")
    print(f"{'x':>10s} {'spacing(x)':>12s} {'spacing(x)/x':>13s}")
    for x in [1.0, 1.5, 2.0, 1000.0, 1e8, 1e16]:
        sp = float(np.spacing(x))
        print(f"{x:10.3g} {sp:12.4e} {sp / x:13.4e}")
    print()
    print("10 進数を倍精度に丸めたときの相対誤差（厳密に計算）")
    print(f"{'x':>8s} {'(fl(x) - x) / x':>18s} {'|.| / u':>8s}")
    for q in [Fraction(1, 10), Fraction(1, 3), Fraction(2, 3), Fraction(7, 10), Fraction(1, 1000)]:
        delta = rounding_error(q)
        print(f"{str(q):>8s} {float(delta):18.6e} {abs(float(delta)) / u:8.4f}")
    print(f"0.1 の倍精度での厳密な値 = {Fraction(0.1)}")
    print(f"                         = {Decimal(0.1)}")


if __name__ == "__main__":
    main()
