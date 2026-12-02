"""桁落ちの例（2 次方程式の解の公式、e^x - 1）と、その回避方法を示す."""

from __future__ import annotations

import math
from decimal import Decimal, getcontext


def quadratic_roots_naive(a: float, b: float, c: float) -> tuple[float, float]:
    """2 次方程式 a x^2 + b x + c = 0 の実数解を解の公式そのままで求める.

    Args:
        a: 2 次の係数（0 でない）。
        b: 1 次の係数。
        c: 定数項。

    Returns:
        2 つの解 ((-b + sqrt(D)) / 2a, (-b - sqrt(D)) / 2a)。判別式 D は非負とする。
    """
    d = math.sqrt(b * b - 4 * a * c)
    return (-b + d) / (2 * a), (-b - d) / (2 * a)


def quadratic_roots_stable(a: float, b: float, c: float) -> tuple[float, float]:
    """桁落ちを避けた形で 2 次方程式の実数解を求める.

    絶対値の大きい解を、b と sqrt(D) が同じ符号で足し合わされる式で求め、
    もう一方の解は解と係数の関係 x1 * x2 = c / a から求める。

    Args:
        a: 2 次の係数（0 でない）。
        b: 1 次の係数。
        c: 定数項。

    Returns:
        2 つの解（絶対値の大きい解, 絶対値の小さい解）。判別式は非負とする。
    """
    d = math.sqrt(b * b - 4 * a * c)
    q = -0.5 * (b + math.copysign(d, b))  # b と copysign(d, b) は同符号なので桁落ちしない
    return q / a, c / q


def small_root_reference(b: float) -> float:
    """x^2 + b x + 1 = 0 の絶対値の小さい解を 50 桁の 10 進演算で求める（誤差の基準にする）.

    Args:
        b: 1 次の係数（|b| > 2）。

    Returns:
        絶対値の小さい解を倍精度に丸めた値。
    """
    getcontext().prec = 50
    bd = Decimal(b)
    return float((-bd + (bd * bd - 4).sqrt()) / 2)


def relative_error(approx: float, exact: float) -> float:
    """相対誤差 |approx - exact| / |exact| を返す."""
    return abs(approx - exact) / abs(exact)


def main() -> None:
    """桁落ちの起きる計算と、式を変形した計算の結果を比べる."""
    print("x^2 + b x + 1 = 0 の絶対値の小さい解（厳密値はほぼ -1/b）")
    print(f"{'b':>8s} {'naive':>24s} {'stable':>24s} {'rel.err(naive)':>15s} {'rel.err(stable)':>15s}")
    for b in [1e2, 1e4, 1e6, 1e8, 1e10]:
        small_naive = quadratic_roots_naive(1.0, b, 1.0)[0]
        small_stable = quadratic_roots_stable(1.0, b, 1.0)[1]
        exact = small_root_reference(b)
        print(f"{b:8.0e} {small_naive:24.16e} {small_stable:24.16e} "
              f"{relative_error(small_naive, exact):15.3e} {relative_error(small_stable, exact):15.3e}")
    print()
    print("e^x - 1 の計算（expm1 は桁落ちしない専用の関数）")
    print(f"{'x':>8s} {'exp(x) - 1':>24s} {'expm1(x)':>24s} {'rel.err(naive)':>15s}")
    for x in [1e-1, 1e-4, 1e-8, 1e-12, 1e-16]:
        naive = math.exp(x) - 1.0
        accurate = math.expm1(x)
        print(f"{x:8.0e} {naive:24.16e} {accurate:24.16e} {relative_error(naive, accurate):15.3e}")
    print()
    print("情報落ち: 大きな数に小さな数を足す")
    print(f"(1e16 + 1.0) - 1e16 = {(1e16 + 1.0) - 1e16}")
    print(f"(1e16 - 1e16) + 1.0 = {(1e16 - 1e16) + 1.0}")


if __name__ == "__main__":
    main()
