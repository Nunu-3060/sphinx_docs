"""問 11.4: 端点で導関数が発散する sqrt(x) に対する複合台形則・シンプソン則の収束次数を調べる."""

from __future__ import annotations

import math

import numpy as np


def trapezoid_sqrt(n: int) -> float:
    """∫_0^1 sqrt(x) dx を小区間 n 個の複合台形則で近似する."""
    x = np.linspace(0.0, 1.0, n + 1)
    y = np.sqrt(x)
    return float((np.sum(y) - 0.5 * (y[0] + y[-1])) / n)


def simpson_sqrt(n: int) -> float:
    """∫_0^1 sqrt(x) dx を小区間 n 個（偶数）の複合シンプソン則で近似する."""
    x = np.linspace(0.0, 1.0, n + 1)
    y = np.sqrt(x)
    return float((y[0] + 4.0 * np.sum(y[1:-1:2]) + 2.0 * np.sum(y[2:-1:2]) + y[-1]) / (3.0 * n))


def main() -> None:
    """n を 2 倍ずつ増やして誤差と、隣り合う誤差の比から求めた次数を表示する."""
    exact = 2.0 / 3.0
    print(f"{'n':>6} {'台形則の誤差':>12} {'次数':>6} {'シンプソン則の誤差':>16} {'次数':>6}")
    prev_t = prev_s = 0.0
    for k in range(2, 15, 2):
        n = 2**k
        et = abs(trapezoid_sqrt(n) - exact)
        es = abs(simpson_sqrt(n) - exact)
        # n を 4 倍にしたときの誤差の比から次数 p を求める: 比 = 4^p
        pt = f"{math.log(prev_t / et, 4):.3f}" if prev_t else ""
        ps = f"{math.log(prev_s / es, 4):.3f}" if prev_s else ""
        print(f"{n:6d} {et:12.3e} {pt:>6} {es:16.3e} {ps:>6}")
        prev_t, prev_s = et, es


if __name__ == "__main__":
    main()
