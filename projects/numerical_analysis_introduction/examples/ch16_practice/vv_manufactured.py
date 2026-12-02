"""製造解の方法（MMS）で、変数係数の拡散方程式を解く差分法のプログラムを検証する."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy.linalg import solve_banded

FloatArray = npt.NDArray[np.float64]

# 解く問題: -(k(x) u')' = f(x)（0 < x < 1）、u(0) = u(1) = 0、係数 k(x) = 1 + x^2
# 製造解として u(x) = e^x sin(πx) を選び、それを満たすように f を作る。


def k_coef(x: FloatArray) -> FloatArray:
    """拡散係数 k(x) = 1 + x^2."""
    return 1.0 + x**2


def u_manufactured(x: FloatArray) -> FloatArray:
    """製造解 u(x) = e^x sin(πx)（両端で 0）."""
    return np.exp(x) * np.sin(np.pi * x)


def f_manufactured(x: FloatArray) -> FloatArray:
    """製造解を方程式に代入して得た右辺 f = -(k u')' = -k' u' - k u''."""
    s, c = np.sin(np.pi * x), np.cos(np.pi * x)
    du = np.exp(x) * (s + np.pi * c)
    d2u = np.exp(x) * ((1.0 - np.pi**2) * s + 2.0 * np.pi * c)
    return -2.0 * x * du - k_coef(x) * d2u


def solve_conservative(n: int, f: Callable[[FloatArray], FloatArray]) -> tuple[FloatArray, FloatArray]:
    """保存形の差分（係数を半整数点で評価）で解く。2 次精度.

    -(k_{i+1/2} (u_{i+1} - u_i) - k_{i-1/2} (u_i - u_{i-1})) / h^2 = f_i

    Args:
        n: 内部の格子点の数（h = 1 / (n + 1)）。
        f: 右辺の関数。

    Returns:
        (内部の格子点の座標, 数値解) の組。
    """
    h = 1.0 / (n + 1)
    x = np.linspace(h, n * h, n)  # 内部の格子点
    kp = k_coef(x + 0.5 * h)  # k_{i+1/2}
    km = k_coef(x - 0.5 * h)  # k_{i-1/2}
    ab = np.zeros((3, n))  # solve_banded 用の帯行列（上・対角・下）
    ab[0, 1:] = -kp[:-1]
    ab[1, :] = kp + km
    ab[2, :-1] = -km[1:]
    return x, solve_banded((1, 1), ab / h**2, f(x))


def solve_buggy(n: int, f: Callable[[FloatArray], FloatArray]) -> tuple[FloatArray, FloatArray]:
    """誤りを含む差分: k(x) u'' だけを離散化し、k' u' の項を落としている（-(k u')' ≠ -k u'')."""
    h = 1.0 / (n + 1)
    x = np.linspace(h, n * h, n)  # 内部の格子点
    k = k_coef(x)
    ab = np.zeros((3, n))
    ab[0, 1:] = -k[:-1]
    ab[1, :] = 2.0 * k
    ab[2, :-1] = -k[1:]
    return x, solve_banded((1, 1), ab / h**2, f(x))


def convergence_table(solver: Callable[[int, Callable[[FloatArray], FloatArray]], tuple[FloatArray, FloatArray]],
                      ns: list[int]) -> FloatArray:
    """格子点の数ごとに製造解との最大誤差を返す."""
    errors = []
    for n in ns:
        x, u = solver(n, f_manufactured)
        errors.append(np.max(np.abs(u - u_manufactured(x))))
    return np.array(errors)


def main() -> None:
    """正しい実装と誤りを含む実装の収束試験を並べる."""
    ns = [2**k - 1 for k in range(3, 11)]
    good = convergence_table(solve_conservative, ns)
    bad = convergence_table(solve_buggy, ns)
    print("製造解 u = e^x sin(πx) との最大誤差と、h を半分にしたときの誤差の比から求めた次数")
    print(f"{'h':>7} {'正しい実装':>11} {'次数':>6} {'誤りを含む実装':>14} {'次数':>6}")
    for i, n in enumerate(ns):
        p_good = "" if i == 0 else f"{np.log2(good[i - 1] / good[i]):.2f}"
        p_bad = "" if i == 0 else f"{np.log2(bad[i - 1] / bad[i]):.2f}"
        print(f"{'1/' + str(n + 1):>7} {good[i]:>11.3e} {p_good:>6} {bad[i]:>14.3e} {p_bad:>6}")


if __name__ == "__main__":
    main()
