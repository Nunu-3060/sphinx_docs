"""問 3.3 の解答: (1 + 1/n)^n が e に近づく速さ（誤差の次数）を測る."""

from __future__ import annotations

import math

import numpy as np


def approx_e(n: float) -> float:
    """(1 + 1/n)^n を計算する."""
    return float((1.0 + 1.0 / n) ** n)


def main() -> None:
    """n を 10 倍ずつ大きくして誤差と傾きを表示する."""
    ns = 10.0 ** np.arange(1, 16)
    errors = np.array([abs(approx_e(n) - math.e) for n in ns])
    print(f"{'n':>8s} {'error':>11s} {'e / (2n)':>11s} {'slope':>8s}")
    for i, (n, e) in enumerate(zip(ns, errors)):
        # 傾き: 両対数グラフで隣の点との間の傾き（h = 1/n に対する次数）
        slope = f"{math.log10(errors[i - 1] / e):8.3f}" if i > 0 else f"{'-':>8s}"
        print(f"{n:8.0e} {e:11.3e} {math.e / (2 * n):11.3e} {slope}")
    # 漸近的な範囲（1e2 <= n <= 1e6）だけで最小二乗法により傾きを当てはめる
    mask = (ns >= 1e2) & (ns <= 1e6)
    p = np.polyfit(np.log(1.0 / ns[mask]), np.log(errors[mask]), 1)[0]
    print(f"1e2 <= n <= 1e6 で当てはめた傾き（h = 1/n に対する次数）= {p:.4f}")


if __name__ == "__main__":
    main()
