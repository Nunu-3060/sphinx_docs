"""テンソル積の求積公式で多重積分を計算し、次元の呪いを確かめる."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from numpy.polynomial import legendre

Array = npt.NDArray[np.float64]
# (点の数, 次元) の配列を受け取り、各点での値を返す関数の型
FuncND = Callable[[Array], Array]


def trapezoid_1d(n: int) -> tuple[Array, Array]:
    """[0, 1] 上の n 点の複合台形則の節点と重み."""
    x = np.linspace(0.0, 1.0, n)
    w = np.full(n, 1.0 / (n - 1))
    w[[0, -1]] *= 0.5
    return x, w


def gauss_1d(n: int) -> tuple[Array, Array]:
    """[0, 1] 上の n 点のガウス・ルジャンドル公式の節点と重み."""
    t, w = legendre.leggauss(n)
    return 0.5 * (t + 1.0), 0.5 * w


def tensor_rule(x1: Array, w1: Array, d: int) -> tuple[Array, Array]:
    """1 次元の公式のテンソル積で、[0, 1]^d 上の公式（節点 n^d 個）を作る.

    Args:
        x1: 1 次元の節点。
        w1: 1 次元の重み。
        d: 次元。

    Returns:
        (形状 (n^d, d) の節点, 形状 (n^d,) の重み) の組。
    """
    grids = np.meshgrid(*([x1] * d), indexing="ij")
    weights = np.meshgrid(*([w1] * d), indexing="ij")
    points = np.stack([g.ravel() for g in grids], axis=1)
    return points, np.prod(np.stack([w.ravel() for w in weights], axis=1), axis=1)


def integrate_nd(f: FuncND, x1: Array, w1: Array, d: int) -> tuple[float, int]:
    """テンソル積の公式で f の [0, 1]^d での積分を計算する.

    Returns:
        (積分の近似値, 関数の評価回数) の組。
    """
    points, weights = tensor_rule(x1, w1, d)
    return float(np.dot(weights, f(points))), int(weights.size)


def gaussian(x: Array) -> Array:
    """例題の被積分関数 exp(-|x|^2)."""
    return np.exp(-np.sum(x * x, axis=1))


def gaussian_exact(d: int) -> float:
    """exp(-|x|^2) の [0, 1]^d での積分の厳密値（1 次元の積分の d 乗）."""
    return (0.5 * math.sqrt(math.pi) * math.erf(1.0)) ** d


def main() -> None:
    """次元を変えて、同じ 1 次元の点数での評価回数と誤差を比べる."""
    print("∫_[0,1]^d exp(-|x|^2) dx を各軸 n 点のテンソル積の公式で計算する")
    print(f"{'d':>2} {'公式':<10} {'n':>3} {'評価回数':>10} {'相対誤差':>10}")
    for d in (1, 2, 3, 4, 5):
        exact = gaussian_exact(d)
        for name, rule, n in (("台形則", trapezoid_1d, 11), ("ガウス", gauss_1d, 4)):
            x1, w1 = rule(n)
            value, evals = integrate_nd(gaussian, x1, w1, d)
            print(f"{d:2d} {name:<10} {n:3d} {evals:10d} {abs(value - exact) / exact:10.1e}")
    print()
    # 台形則で相対誤差 1e-6 を得るのに必要な各軸の点数を 1 次元で求め、d 次元の評価回数を見積もる
    n = 2
    while True:
        x1, w1 = trapezoid_1d(n)
        value, _ = integrate_nd(gaussian, x1, w1, 1)
        if abs(value - gaussian_exact(1)) / gaussian_exact(1) < 1e-6:
            break
        n += 1
    print(f"台形則で 1 次元の相対誤差が 1e-6 を下回る点数: n = {n}")
    for d in (1, 2, 3, 6, 10):
        print(f"  d = {d:2d} で同程度の精度に必要な評価回数の目安: n^d = {float(n) ** d:.1e}")


if __name__ == "__main__":
    main()
