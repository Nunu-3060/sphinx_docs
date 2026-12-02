"""問 2.3 の解答: sqrt(x + 1) - sqrt(x) を桁落ちしない形に変形して計算する."""

from __future__ import annotations

import math
from decimal import Decimal, getcontext


def diff_naive(x: float) -> float:
    """sqrt(x + 1) - sqrt(x) をそのまま計算する（x が大きいと桁落ちする）."""
    return math.sqrt(x + 1.0) - math.sqrt(x)


def diff_stable(x: float) -> float:
    """分子を有理化した 1 / (sqrt(x + 1) + sqrt(x)) で計算する（桁落ちしない）."""
    return 1.0 / (math.sqrt(x + 1.0) + math.sqrt(x))


def diff_reference(x: float) -> float:
    """50 桁の 10 進演算で sqrt(x + 1) - sqrt(x) を計算する（誤差の基準）."""
    getcontext().prec = 50
    xd = Decimal(x)
    return float((xd + 1).sqrt() - xd.sqrt())


def main() -> None:
    """x を大きくしながら、2 つの計算方法の相対誤差を比べる."""
    print(f"{'x':>8s} {'naive':>24s} {'stable':>24s} {'rel.err(naive)':>15s} {'rel.err(stable)':>15s}")
    for x in [1e2, 1e5, 1e8, 1e11, 1e14, 1e16]:
        ref = diff_reference(x)
        a, b = diff_naive(x), diff_stable(x)
        print(f"{x:8.0e} {a:24.16e} {b:24.16e} {abs(a - ref) / ref:15.3e} {abs(b - ref) / ref:15.3e}")


if __name__ == "__main__":
    main()
