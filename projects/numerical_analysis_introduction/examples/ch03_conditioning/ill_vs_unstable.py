"""「悪い問題」（悪条件）と「悪い解き方」（不安定なアルゴリズム）を見分ける例."""

from __future__ import annotations

import math

import numpy as np
import numpy.typing as npt

# (x - 1)^7 を展開した多項式の係数（高次から）: x^7 - 7x^6 + 21x^5 - 35x^4 + 35x^3 - 21x^2 + 7x - 1
POLY7 = [1.0, -7.0, 21.0, -35.0, 35.0, -21.0, 7.0, -1.0]


def horner(coeffs: list[float], x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """ホーナー法で多項式を評価する（係数は高次から並べる）.

    Args:
        coeffs: 多項式の係数 [a_n, a_{n-1}, ..., a_0]。
        x: 評価する点の配列。

    Returns:
        各点での多項式の値。
    """
    p = np.zeros_like(x)
    for a in coeffs:
        p = p * x + a
    return p


def poly_condition_number(coeffs: list[float], x: float) -> float:
    """係数の相対的な摂動に対する多項式の値の条件数 sum |a_i x^i| / |p(x)| を返す.

    Args:
        coeffs: 多項式の係数（高次から）。
        x: 評価する点（p(x) != 0）。

    Returns:
        条件数。
    """
    n = len(coeffs) - 1
    total = sum(abs(a) * abs(x) ** (n - i) for i, a in enumerate(coeffs))
    return total / abs((x - 1.0) ** 7)  # この例では p(x) = (x - 1)^7 を正確に計算できる


def one_minus_cos_naive(x: float) -> float:
    """1 - cos x をそのまま計算する（x が小さいと桁落ちする）."""
    return 1.0 - math.cos(x)


def one_minus_cos_stable(x: float) -> float:
    """1 - cos x = 2 sin^2(x / 2) と変形して計算する（桁落ちしない）."""
    return 2.0 * math.sin(x / 2) ** 2


def main() -> None:
    """2 つの例で誤差の原因を比べる."""
    print("例 1: (x - 1)^7 を展開形（ホーナー法）と因数分解形で評価する")
    print(f"{'x':>8s} {'expanded':>12s} {'factored':>12s} {'cond':>10s}")
    for x in [1.1, 1.01, 1.001, 0.999]:
        expanded = float(horner(POLY7, np.array([x]))[0])
        factored = (x - 1.0) ** 7
        print(f"{x:8.3f} {expanded:12.4e} {factored:12.4e} {poly_condition_number(POLY7, x):10.2e}")
    print()
    print("例 2: 1 - cos x（問題の条件数は x -> 0 で 2 に近づく）")
    print(f"{'x':>8s} {'naive':>24s} {'stable':>24s} {'rel.err(naive)':>15s}")
    for x in [1e-1, 1e-3, 1e-5, 1e-7, 1e-9]:
        naive = one_minus_cos_naive(x)
        stable = one_minus_cos_stable(x)
        print(f"{x:8.0e} {naive:24.16e} {stable:24.16e} {abs(naive - stable) / stable:15.3e}")


if __name__ == "__main__":
    main()
