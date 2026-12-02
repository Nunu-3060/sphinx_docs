"""端点の特異性と無限区間を、変数変換と二重指数関数型（tanh-sinh）積分で扱う."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from numpy.polynomial import legendre

Array = npt.NDArray[np.float64]
VecFunc = Callable[[Array], Array]


def tanh_sinh_points(h: float, t_max: float = 4.0) -> tuple[Array, Array]:
    """[0, 1] 上の tanh-sinh 公式の節点と重みを作る.

    変数変換 x = (1 + tanh(pi/2 sinh t)) / 2 を施し、t について刻み幅 h の台形則を使う。
    重みは端点に向かって二重指数関数的に小さくなる。

    Args:
        h: t についての刻み幅。
        t_max: t を打ち切る範囲 [-t_max, t_max]。

    Returns:
        (節点, 重み) の組。
    """
    t = h * np.arange(-math.floor(t_max / h), math.floor(t_max / h) + 1)
    u = 0.5 * np.pi * np.sinh(t)
    # x = 1 / (1 + e^(-2u)) と書くと、左端 0 の近くの小さな x も相対精度よく計算できる
    x = 1.0 / (1.0 + np.exp(-2.0 * u))
    w = h * 0.5 * np.pi * np.cosh(t) / (2.0 * np.cosh(u) ** 2)  # dx/dt に台形則の h を掛けたもの
    return x, w


def tanh_sinh(f: VecFunc, a: float, b: float, h: float, t_max: float = 4.0) -> tuple[float, int]:
    """tanh-sinh 公式（二重指数関数型積分）で f の [a, b] での積分を近似する.

    端点では関数を評価しないので、端点で発散する（積分可能な）特異性を持つ関数にも使える。
    丸めで端点と一致してしまう節点は除く（その重みは無視できるほど小さい）。

    Args:
        f: 被積分関数（配列を受け取る）。
        a: 積分区間の左端。
        b: 積分区間の右端。
        h: t についての刻み幅（半分にすると正しい桁数がおよそ 2 倍になる）。
        t_max: t を打ち切る範囲。

    Returns:
        (積分の近似値, 関数の評価回数) の組。
    """
    s, w = tanh_sinh_points(h, t_max)
    x = a + (b - a) * s
    inside = (x > a) & (x < b)
    return float((b - a) * np.dot(w[inside], f(x[inside]))), int(np.count_nonzero(inside))


def to_unit_interval(f: VecFunc) -> VecFunc:
    """∫_0^∞ f(x) dx を x = t / (1 - t) で ∫_0^1 g(t) dt に変換した被積分関数 g を返す."""
    def g(t: Array) -> Array:
        x = t / (1.0 - t)
        return f(x) / (1.0 - t) ** 2
    return g


def gauss_legendre(f: VecFunc, a: float, b: float, n: int) -> float:
    """比較のための n 点のガウス・ルジャンドル公式."""
    t, w = legendre.leggauss(n)
    return float(0.5 * (b - a) * np.dot(w, f(0.5 * (b - a) * t + 0.5 * (a + b))))


def inv_sqrt(x: Array) -> Array:
    """1 / sqrt(x)（x = 0 で発散する）."""
    return 1.0 / np.sqrt(x)


def log_x(x: Array) -> Array:
    """log x（x = 0 で発散する）."""
    return np.log(x)


def lorentz(x: Array) -> Array:
    """1 / (1 + x^2)（無限区間での積分は pi / 2）."""
    return 1.0 / (1.0 + x * x)


def exp_over_sqrt(x: Array) -> Array:
    """e^(-x) / sqrt(x)（無限区間での積分は sqrt(pi)）."""
    return np.exp(-x) / np.sqrt(x)


def main() -> None:
    """端点の特異性と無限区間の積分を、ガウス・ルジャンドル公式と tanh-sinh 公式で比べる."""
    print("[0, 1] で端点 x = 0 に特異性がある積分")
    cases: list[tuple[str, VecFunc, float]] = [
        ("1/sqrt(x)", inv_sqrt, 2.0),
        ("log x", log_x, -1.0),
    ]
    for name, f, exact in cases:
        print(f"∫_0^1 {name} dx = {exact}")
        print(f"{'h':>8} {'評価回数':>6} {'tanh-sinh の誤差':>16} {'同じ点数のガウスの誤差':>20}")
        for k in range(0, 6):
            h = 2.0**-k
            value, n = tanh_sinh(f, 0.0, 1.0, h)
            e_gl = abs(gauss_legendre(f, 0.0, 1.0, n) - exact)
            print(f"{h:8.4f} {n:8d} {abs(value - exact):16.1e} {e_gl:20.1e}")
        print()

    print("無限区間 [0, ∞) の積分（x = t / (1 - t) で [0, 1) に変換して tanh-sinh 公式を使う）")
    inf_cases: list[tuple[str, VecFunc, float]] = [
        ("1/(1+x^2)", lorentz, 0.5 * math.pi),
        ("e^(-x)/sqrt(x)", exp_over_sqrt, math.sqrt(math.pi)),
    ]
    for name, f, exact in inf_cases:
        g = to_unit_interval(f)
        print(f"∫_0^∞ {name} dx = {exact:.15f}")
        for h in (0.5, 0.25, 0.125):
            with np.errstate(over="ignore", divide="ignore", invalid="ignore"):
                value, n = tanh_sinh(g, 0.0, 1.0, h)
            print(f"  h = {h:5.3f}: 評価回数 {n:3d}  誤差 {abs(value - exact):.1e}")


if __name__ == "__main__":
    main()
