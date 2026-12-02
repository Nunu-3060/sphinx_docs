"""周期関数の 1 周期にわたる積分で、台形則が指数関数的に収束することを確かめる."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy.special import i0

Array = npt.NDArray[np.float64]
VecFunc = Callable[[Array], Array]


def periodic_trapezoid(f: VecFunc, period: float, n: int) -> float:
    """周期 period の関数の 1 周期の積分を n 点の台形則で近似する.

    周期関数では両端の値が等しいので、台形則は等間隔の n 点の値の和に刻み幅を掛けたものになる。

    Args:
        f: 周期関数（配列を受け取る）。
        period: 周期。
        n: 点の数（刻み幅 h = period / n）。

    Returns:
        積分の近似値。
    """
    x = period * np.arange(n) / n
    return float(period / n * np.sum(f(x)))


def trapezoid(f: VecFunc, a: float, b: float, n: int) -> float:
    """比較のための複合台形則（n は小区間の数）."""
    x = np.linspace(a, b, n + 1)
    y = f(x)
    return float((b - a) / n * (np.sum(y) - 0.5 * (y[0] + y[-1])))


def exp_cos(x: Array) -> Array:
    """e^(cos x)（すべての複素数で正則な周期関数）."""
    return np.exp(np.cos(x))


def make_rational(a: float) -> VecFunc:
    """1 / (a + cos x) を返す（a > 1。複素平面の Im x = ±arccosh(a) に特異点を持つ）."""
    def f(x: Array) -> Array:
        return 1.0 / (a + np.cos(x))
    return f


def main() -> None:
    """周期関数と周期的でない関数で台形則の誤差を比べる."""
    two_pi = 2.0 * math.pi
    cases: list[tuple[str, VecFunc, float]] = [
        ("e^cos x", exp_cos, two_pi * float(i0(1.0))),
        ("1/(2+cos x)", make_rational(2.0), two_pi / math.sqrt(3.0)),
        ("1/(1.1+cos x)", make_rational(1.1), two_pi / math.sqrt(1.1**2 - 1.0)),
    ]
    print("1 周期 [0, 2π] の積分に対する台形則の誤差")
    print(f"{'n':>4} " + " ".join(f"{name:>14}" for name, _, _ in cases) + f" {'e^x on [0,1]':>14}")
    for n in (4, 8, 12, 16, 24, 32, 48, 64):
        errs = [abs(periodic_trapezoid(f, two_pi, n) - exact) for _, f, exact in cases]
        e_np = abs(trapezoid(np.exp, 0.0, 1.0, n) - (math.e - 1.0))
        print(f"{n:4d} " + " ".join(f"{e:14.1e}" for e in errs) + f" {e_np:14.1e}")
    print()
    # 1/(a + cos x) の台形則の誤差は厳密に 2 I r^n / (1 - r^n)（r = exp(-arccosh(a))、I は積分値）
    print("1/(a+cos x) の n = 16 での誤差の理論値 2 I r^n / (1 - r^n)、r = exp(-arccosh(a))")
    for a in (2.0, 1.1):
        r = math.exp(-math.acosh(a))
        exact = two_pi / math.sqrt(a * a - 1.0)
        print(f"  a = {a}: arccosh(a) = {math.acosh(a):.4f}, 理論値 = {2 * exact * r**16 / (1 - r**16):.1e}")


if __name__ == "__main__":
    main()
