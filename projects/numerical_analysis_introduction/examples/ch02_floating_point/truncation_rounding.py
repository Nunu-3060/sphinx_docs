"""前進差分による微分の近似で、打ち切り誤差と丸め誤差の兼ね合いを調べる."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np


def forward_difference(f: Callable[[float], float], x: float, h: float) -> float:
    """前進差分 (f(x + h) - f(x)) / h で f'(x) を近似する.

    Args:
        f: 微分する関数。
        x: 微分係数を求める点。
        h: 刻み幅（正）。

    Returns:
        f'(x) の近似値。
    """
    return (f(x + h) - f(x)) / h


def main() -> None:
    """刻み幅 h を 10^-1 から 10^-15 まで変えて誤差を表示する."""
    x = 1.0
    exact = math.cos(x)  # sin の導関数は cos
    u = np.finfo(float).eps / 2
    print("f(x) = sin x の x = 1 での微分を前進差分で近似する")
    print(f"{'h':>8s} {'approx':>20s} {'error':>11s} {'trunc ~ h/2':>12s} {'round ~ 2u/h':>13s}")
    for k in range(1, 16):
        h = 10.0**-k
        approx = forward_difference(math.sin, x, h)
        error = abs(approx - exact)
        # 誤差の目安: 打ち切り誤差 |f''(x)| h / 2、丸め誤差 2 u |f(x)| / h
        trunc = abs(math.sin(x)) * h / 2
        rnd = 2 * u * abs(math.sin(x)) / h
        print(f"{h:8.0e} {approx:20.16f} {error:11.3e} {trunc:12.3e} {rnd:13.3e}")
    h_opt = 2 * math.sqrt(u)  # f'' と f が同程度のときの最適な刻み幅の目安
    print(f"最適な刻み幅の目安 2 sqrt(u) = {h_opt:.3e}")


if __name__ == "__main__":
    main()
