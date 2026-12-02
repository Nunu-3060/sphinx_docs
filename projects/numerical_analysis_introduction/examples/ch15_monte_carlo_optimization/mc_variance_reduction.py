"""分散減少法（重点サンプリングと制御変量）の効果を確かめる."""

from __future__ import annotations

import math

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def tail_probability_exact(c: float) -> float:
    """標準正規分布の裾の確率 P(Z > c) の正確な値（相補誤差関数で計算する）."""
    return 0.5 * math.erfc(c / math.sqrt(2.0))


def tail_plain(c: float, n: int, rng: np.random.Generator) -> tuple[float, float]:
    """素朴なモンテカルロ法で P(Z > c) を推定する.

    Args:
        c: しきい値。
        n: 標本数。
        rng: 乱数生成器。

    Returns:
        (推定値, 標準誤差) の組。
    """
    z = rng.standard_normal(n)
    y = (z > c).astype(np.float64)  # 指示関数
    return float(y.mean()), float(y.std(ddof=1) / np.sqrt(n))


def tail_importance(c: float, n: int, rng: np.random.Generator) -> tuple[float, float]:
    """平均を c にずらした正規分布 N(c, 1) からの重点サンプリングで P(Z > c) を推定する.

    重みは φ(x) / φ(x - c) = exp(-c x + c^2 / 2) である（φ は標準正規分布の密度）。

    Args:
        c: しきい値。
        n: 標本数。
        rng: 乱数生成器。

    Returns:
        (推定値, 標準誤差) の組。
    """
    x = c + rng.standard_normal(n)  # 提案分布 N(c, 1) からの標本
    w = np.exp(-c * x + 0.5 * c * c)  # 尤度比（重み）
    y = (x > c) * w
    return float(y.mean()), float(y.std(ddof=1) / np.sqrt(n))


def exp_plain(n: int, rng: np.random.Generator) -> tuple[float, float]:
    """素朴なモンテカルロ法で E[e^U] = e - 1（U ~ U(0, 1)）を推定する."""
    y = np.exp(rng.random(n))
    return float(y.mean()), float(y.std(ddof=1) / np.sqrt(n))


def exp_control_variate(n: int, rng: np.random.Generator) -> tuple[float, float]:
    """制御変量 U（平均 1/2 が既知）を使って E[e^U] を推定する.

    推定量は Y - b (U - 1/2) で、係数 b は標本から求めた最適値 Cov(Y, U) / Var(U) を使う。

    Args:
        n: 標本数。
        rng: 乱数生成器。

    Returns:
        (推定値, 標準誤差) の組。
    """
    u = rng.random(n)
    y = np.exp(u)
    b = np.cov(y, u)[0, 1] / np.var(u, ddof=1)  # 最適な係数の推定値
    z = y - b * (u - 0.5)
    return float(z.mean()), float(z.std(ddof=1) / np.sqrt(n))


def main() -> None:
    """2 つの例で、素朴な方法と分散減少法の標準誤差を比べる."""
    rng = np.random.default_rng(1504)
    n = 100_000

    c = 4.0
    exact = tail_probability_exact(c)
    print(f"例 1: P(Z > {c}) = {exact:.6e}、標本数 N = {n}")
    for name, func in [("素朴な方法", tail_plain), ("重点サンプリング", tail_importance)]:
        est, se = func(c, n, rng)
        print(f"  {name:<10} 推定値 {est:.6e}  標準誤差 {se:.2e}  相対誤差 {abs(est - exact) / exact:.2e}")

    exact2 = math.e - 1.0
    print(f"例 2: E[e^U] = e - 1 = {exact2:.6f}、標本数 N = {n}")
    results = [("素朴な方法", exp_plain(n, rng)), ("制御変量", exp_control_variate(n, rng))]
    for name, (est, se) in results:
        print(f"  {name:<10} 推定値 {est:.6f}  標準誤差 {se:.2e}  誤差 {abs(est - exact2):.2e}")
    ratio = (results[0][1][1] / results[1][1][1]) ** 2
    print(f"  分散の比（素朴 / 制御変量）: {ratio:.1f}")


if __name__ == "__main__":
    main()
