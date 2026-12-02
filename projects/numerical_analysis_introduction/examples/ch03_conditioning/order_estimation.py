"""差分近似の誤差を刻み幅 h を変えて測り、誤差の次数 p を両対数グラフの傾きとして推定する."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt


def forward_diff(f: Callable[[float], float], x: float, h: float) -> float:
    """前進差分 (f(x + h) - f(x)) / h（誤差 O(h)）."""
    return (f(x + h) - f(x)) / h


def central_diff(f: Callable[[float], float], x: float, h: float) -> float:
    """中心差分 (f(x + h) - f(x - h)) / (2h)（誤差 O(h^2)）."""
    return (f(x + h) - f(x - h)) / (2 * h)


def fit_order(h: npt.NDArray[np.float64], err: npt.NDArray[np.float64]) -> tuple[float, float]:
    """log(err) = p log(h) + log(C) を最小二乗法で当てはめ、次数 p と定数 C を返す.

    Args:
        h: 刻み幅の配列。
        err: 各刻み幅での誤差の配列（正）。

    Returns:
        (次数 p, 定数 C)。
    """
    p, log_c = np.polyfit(np.log(h), np.log(err), 1)
    return float(p), float(math.exp(log_c))


def observed_orders(err: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """刻み幅を半分ずつにしたときの誤差の比から次数を求める: p = log2(e(h) / e(h/2)).

    Args:
        err: h, h/2, h/4, ... での誤差の配列。

    Returns:
        隣り合う 2 つの誤差から求めた次数の配列。
    """
    return np.log2(err[:-1] / err[1:])


def orders_without_exact(q: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """厳密値を使わずに次数を推定する: p = log2((Q(h) - Q(h/2)) / (Q(h/2) - Q(h/4))).

    Args:
        q: h, h/2, h/4, ... での近似値の配列。

    Returns:
        連続する 3 つの近似値から求めた次数の配列。
    """
    d = np.diff(q)  # Q(h/2) - Q(h), Q(h/4) - Q(h/2), ...
    return np.log2(np.abs(d[:-1] / d[1:]))


def main() -> None:
    """f(x) = exp(x) の x = 1 での微分の誤差を調べる."""
    f, x, exact = math.exp, 1.0, math.e
    h = 0.1 / 2.0 ** np.arange(8.0)  # 0.1, 0.05, ..., 0.1 / 128
    for name, rule in [("forward", forward_diff), ("central", central_diff)]:
        q = np.array([rule(f, x, hi) for hi in h])
        err = np.abs(q - exact)
        p, c = fit_order(h, err)
        print(f"{name}: 当てはめた傾き p = {p:.4f}（C = {c:.4f}）")
        print(f"{'h':>11s} {'error':>11s} {'log2 ratio':>11s} {'no exact':>9s}")
        ratio = observed_orders(err)
        no_exact = orders_without_exact(q)
        for i, hi in enumerate(h):
            r = f"{ratio[i - 1]:11.4f}" if i >= 1 else f"{'-':>11s}"
            ne = f"{no_exact[i - 2]:9.4f}" if i >= 2 else f"{'-':>9s}"
            print(f"{hi:11.4e} {err[i]:11.3e} {r} {ne}")
        print()
    # 刻み幅を小さくしすぎると丸め誤差が支配的になり、傾きが崩れる
    print("刻み幅を極端に小さくした場合（中心差分）")
    print(f"{'h':>9s} {'error':>11s}")
    for k in range(3, 13):
        hk = 10.0**-k
        print(f"{hk:9.0e} {abs(central_diff(f, x, hk) - exact):11.3e}")


if __name__ == "__main__":
    main()
