"""複素ステップ微分で桁落ちを起こさずに導関数を求める."""

from __future__ import annotations

import cmath
import math
from collections.abc import Callable

# 複素数を受け取り複素数を返す関数の型（解析的な関数を想定する）
ComplexFunc = Callable[[complex], complex]


def complex_step(f: ComplexFunc, x: float, h: float = 1e-20) -> float:
    """複素ステップ微分 f'(x) ≈ Im f(x + ih) / h を計算する.

    f は実数の x で実数値をとり、複素数の引数に対しても計算できる解析的な関数でなければならない。
    差を取らないので桁落ちが起きず、h をいくらでも小さくできる。

    Args:
        f: 微分する関数（複素数を受け付ける）。
        x: 微分する点（実数）。
        h: 虚数方向の刻み幅。

    Returns:
        f'(x) の近似値。
    """
    return f(complex(x, h)).imag / h


def central_diff(f: ComplexFunc, x: float, h: float) -> float:
    """比較のための中心差分（実数の点で評価し、実部を使う）."""
    return (f(x + h) - f(x - h)).real / (2.0 * h)


def g(z: complex) -> complex:
    """例題の関数 g(z) = e^z / sqrt(sin(z)^3 + cos(z)^3)（Squire と Trapp の例）."""
    return cmath.exp(z) / cmath.sqrt(cmath.sin(z) ** 3 + cmath.cos(z) ** 3)


def g_prime(x: float) -> float:
    """g の導関数の厳密値（実数の x）."""
    s, c = math.sin(x), math.cos(x)
    q = s**3 + c**3
    dq = 3 * s**2 * c - 3 * c**2 * s
    return math.exp(x) / math.sqrt(q) * (1.0 - dq / (2.0 * q))


def main() -> None:
    """中心差分と複素ステップ微分の誤差を、刻み幅を変えながら比較する."""
    x = 1.5
    exact = g_prime(x)
    print(f"g'({x}) の厳密値 = {exact:.16f}")
    print(f"{'h':>8} {'中心差分の誤差':>14} {'複素ステップの誤差':>16}")
    for k in (1, 2, 4, 6, 8, 10, 12, 16, 20, 100, 300):
        h = 10.0**-k
        e_c = abs(central_diff(g, x, h) - exact)
        e_cs = abs(complex_step(g, x, h) - exact)
        print(f"{h:8.0e} {e_c:14.2e} {e_cs:16.2e}")


if __name__ == "__main__":
    main()
