"""逆関数法と棄却法で、一様乱数から指定した分布の乱数を作る."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def inverse_transform_exponential(lam: float, n: int, rng: np.random.Generator) -> FloatArray:
    """逆関数法で指数分布 Exp(lam) の乱数を n 個作る.

    累積分布関数 F(x) = 1 - exp(-lam x) の逆関数 x = -log(1 - u) / lam に一様乱数 u を代入する。

    Args:
        lam: 指数分布の率パラメータ（平均は 1 / lam）。
        n: 作る乱数の個数。
        rng: 乱数生成器。

    Returns:
        指数分布に従う乱数の配列。
    """
    u = rng.random(n)  # [0, 1) の一様乱数
    return -np.log1p(-u) / lam  # log(1 - u) を log1p で精度よく計算する


def beta25_pdf(x: FloatArray) -> FloatArray:
    """ベータ分布 Beta(2, 5) の確率密度関数 30 x (1 - x)^4 （0 <= x <= 1）."""
    return 30.0 * x * (1.0 - x) ** 4


# Beta(2, 5) の密度の最大値（x = 1/5 で最大）。棄却法の上界 M に使う
BETA25_MAX = 30.0 * 0.2 * 0.8**4


def rejection_sampling(
    pdf: Callable[[FloatArray], FloatArray],
    a: float,
    b: float,
    m: float,
    n: int,
    rng: np.random.Generator,
) -> tuple[FloatArray, float]:
    """区間 [a, b] 上の一様分布を提案分布とする棄却法で、密度 pdf の乱数を n 個作る.

    提案 x ~ U(a, b) と y ~ U(0, m) を作り、y <= pdf(x) のときだけ x を採用する。
    m は区間上の pdf の最大値以上でなければならない。

    Args:
        pdf: 目標の確率密度関数（配列を受け取り配列を返す）。
        a: 区間の左端。
        b: 区間の右端。
        m: pdf の上界。
        n: 作る乱数の個数。
        rng: 乱数生成器。

    Returns:
        (採用した乱数の配列, 採択率) の組。
    """
    accepted: list[FloatArray] = []
    count = 0
    n_proposed = 0
    while count < n:
        batch = max(1000, 2 * (n - count))  # まとめて提案してベクトル化する
        x = rng.uniform(a, b, batch)
        y = rng.uniform(0.0, m, batch)
        keep = x[y <= pdf(x)]
        accepted.append(keep)
        count += keep.size
        n_proposed += batch
    samples = np.concatenate(accepted)[:n]
    return samples, count / n_proposed


def main() -> None:
    """2 つの方法で作った乱数の平均・分散を理論値と比べる."""
    rng = np.random.default_rng(15)
    n = 100_000

    lam = 2.0
    x = inverse_transform_exponential(lam, n, rng)
    print(f"逆関数法: 指数分布 Exp({lam})、{n} 個")
    print(f"  標本平均 {x.mean():.5f} （理論値 {1 / lam:.5f}）")
    print(f"  標本分散 {x.var():.5f} （理論値 {1 / lam**2:.5f}）")

    y, rate = rejection_sampling(beta25_pdf, 0.0, 1.0, BETA25_MAX, n, rng)
    print(f"棄却法: ベータ分布 Beta(2, 5)、{n} 個、上界 M = {BETA25_MAX:.4f}")
    print(f"  標本平均 {y.mean():.5f} （理論値 {2 / 7:.5f}）")
    print(f"  標本分散 {y.var():.5f} （理論値 {10 / (49 * 8):.5f}）")
    print(f"  採択率   {rate:.4f} （理論値 1/M = {1 / BETA25_MAX:.4f}）")


if __name__ == "__main__":
    main()
