"""問 2.5 の解答: 分散の 1 パス公式と 2 パス公式・ウェルフォード法の精度を比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt


def variance_one_pass(x: npt.NDArray[np.float64]) -> float:
    """分散を E[x^2] - E[x]^2 で計算する（平均が大きいと桁落ちする）."""
    n = len(x)
    s = float(np.sum(x))
    s2 = float(np.sum(x * x))
    return s2 / n - (s / n) ** 2


def variance_two_pass(x: npt.NDArray[np.float64]) -> float:
    """先に平均を求め、平均からの偏差の 2 乗の平均として分散を計算する."""
    mean = float(np.mean(x))
    return float(np.mean((x - mean) ** 2))


def variance_welford(x: npt.NDArray[np.float64]) -> float:
    """ウェルフォード法（データを 1 回なめるだけで、桁落ちしにくい逐次更新）で分散を計算する."""
    mean = 0.0
    m2 = 0.0  # 偏差の 2 乗和
    for k, xk in enumerate(x.tolist(), start=1):
        delta = xk - mean
        mean += delta / k
        m2 += delta * (xk - mean)
    return m2 / len(x)


def main() -> None:
    """平均値を大きくずらしたデータで 3 つの方法を比べる（真の分散はずらす前と同じ）."""
    rng = np.random.default_rng(1)
    base = rng.standard_normal(10_000)  # 平均 0、分散 1 程度のデータ
    true_var = variance_two_pass(base)  # ずらす前のデータの分散を基準にする
    print(f"基準の分散 = {true_var:.12f}")
    print(f"{'shift':>8s} {'one-pass':>16s} {'two-pass':>16s} {'Welford':>16s}")
    for shift in [0.0, 1e4, 1e6, 1e8, 1e10]:
        x = base + shift
        print(f"{shift:8.0e} {variance_one_pass(x):16.9e} {variance_two_pass(x):16.9e} {variance_welford(x):16.9e}")


if __name__ == "__main__":
    main()
