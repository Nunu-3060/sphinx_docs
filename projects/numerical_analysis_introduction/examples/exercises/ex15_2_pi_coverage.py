"""問 15.2 の解答: モンテカルロ法で π を推定し、95 % 信頼区間の被覆率を調べる."""

from __future__ import annotations

import numpy as np


def estimate_pi(n: int, rng: np.random.Generator) -> tuple[float, float]:
    """単位正方形に n 点を置き、四分円 x^2 + y^2 <= 1 に入る割合から π を推定する.

    Args:
        n: 点の数。
        rng: 乱数生成器。

    Returns:
        (π の推定値, 標準誤差) の組。
    """
    xy = rng.random((n, 2))
    hit = (np.sum(xy**2, axis=1) <= 1.0).astype(np.float64)
    y = 4.0 * hit  # E[4 × 指示関数] = π
    return float(y.mean()), float(y.std(ddof=1) / np.sqrt(n))


def coverage(n: int, trials: int, rng: np.random.Generator) -> float:
    """推定値 ± 1.96 × 標準誤差 の区間が π を含む割合を trials 回の試行で求める."""
    hits = 0
    for _ in range(trials):
        est, se = estimate_pi(n, rng)
        hits += int(abs(est - np.pi) <= 1.96 * se)
    return hits / trials


def main() -> None:
    """標本数ごとの推定値の例と被覆率を表示する."""
    rng = np.random.default_rng(152)
    print(f"{'N':>8} {'推定値の例':>10} {'標準誤差':>10} {'被覆率 (2000 回)':>16}")
    for n in [10, 30, 100, 1000, 10000]:
        est, se = estimate_pi(n, rng)
        print(f"{n:>8d} {est:>10.5f} {se:>10.2e} {coverage(n, 2000, rng):>16.3f}")


if __name__ == "__main__":
    main()
