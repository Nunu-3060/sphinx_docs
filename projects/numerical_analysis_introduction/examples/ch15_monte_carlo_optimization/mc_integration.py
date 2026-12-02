"""モンテカルロ積分で定積分を求め、誤差が 1/√N で減ることと信頼区間を確かめる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def mc_integrate(
    f: Callable[[FloatArray], FloatArray],
    a: float,
    b: float,
    n: int,
    rng: np.random.Generator,
) -> tuple[float, float]:
    """区間 [a, b] での f の積分をモンテカルロ法で推定する.

    Args:
        f: 被積分関数（配列を受け取り配列を返す）。
        a: 積分区間の左端。
        b: 積分区間の右端。
        n: 標本数。
        rng: 乱数生成器。

    Returns:
        (積分の推定値, 推定値の標準誤差) の組。
    """
    x = rng.uniform(a, b, n)
    y = (b - a) * f(x)  # E[(b - a) f(X)] = 積分値
    estimate = float(y.mean())
    stderr = float(y.std(ddof=1) / np.sqrt(n))  # 標本標準偏差 / √N
    return estimate, stderr


def confidence_interval(estimate: float, stderr: float, z: float = 1.96) -> tuple[float, float]:
    """中心極限定理に基づく信頼区間（既定は 95 %）を返す."""
    return estimate - z * stderr, estimate + z * stderr


def rms_error_vs_n(
    f: Callable[[FloatArray], FloatArray],
    a: float,
    b: float,
    exact: float,
    ns: list[int],
    repeats: int,
    rng: np.random.Generator,
) -> FloatArray:
    """標本数ごとに推定を repeats 回くり返し、誤差の二乗平均平方根を返す."""
    errors = np.empty(len(ns))
    for i, n in enumerate(ns):
        est = np.array([mc_integrate(f, a, b, n, rng)[0] for _ in range(repeats)])
        errors[i] = np.sqrt(np.mean((est - exact) ** 2))
    return errors


def main() -> None:
    """∫_0^1 e^x dx = e - 1 をモンテカルロ法で求める."""
    rng = np.random.default_rng(1500)
    exact = np.e - 1.0

    print("推定値と 95 % 信頼区間（真値 e - 1 = 1.718282）")
    print(f"{'N':>9} {'推定値':>10} {'標準誤差':>10} {'95 % 信頼区間':>24} {'真値を含む':>6}")
    for n in [100, 1_000, 10_000, 100_000, 1_000_000]:
        est, se = mc_integrate(np.exp, 0.0, 1.0, n, rng)
        lo, hi = confidence_interval(est, se)
        inside = "はい" if lo <= exact <= hi else "いいえ"
        print(f"{n:>9d} {est:>10.6f} {se:>10.2e}   [{lo:.6f}, {hi:.6f}] {inside:>6}")

    ns = [10**k for k in range(2, 6)]
    errors = rms_error_vs_n(np.exp, 0.0, 1.0, exact, ns, 200, rng)
    sigma = np.sqrt((np.exp(2.0) - 1.0) / 2.0 - exact**2)  # f(X) の標準偏差（理論値）
    print()
    print("誤差の二乗平均平方根（200 回の平均）と理論値 σ/√N")
    print(f"{'N':>9} {'RMS 誤差':>10} {'σ/√N':>10}")
    for n, e in zip(ns, errors):
        print(f"{n:>9d} {e:>10.3e} {sigma / np.sqrt(n):>10.3e}")
    slope = np.polyfit(np.log(ns), np.log(errors), 1)[0]
    print(f"両対数での傾き: {slope:.3f}")

    # 信頼区間が真値を含む割合（被覆率）を 1000 回の試行で調べる
    hits = 0
    trials = 1000
    for _ in range(trials):
        lo, hi = confidence_interval(*mc_integrate(np.exp, 0.0, 1.0, 1000, rng))
        hits += int(lo <= exact <= hi)
    print(f"N = 1000 の 95 % 信頼区間が真値を含んだ割合: {hits / trials:.3f}")


if __name__ == "__main__":
    main()
