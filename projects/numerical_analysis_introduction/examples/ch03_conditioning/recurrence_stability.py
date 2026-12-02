"""漸化式 I_n = 1 - n I_{n-1} の前向きの計算が不安定であることを示す."""

from __future__ import annotations

import math

import numpy as np
import numpy.typing as npt
from scipy import integrate


def forward_recurrence(n_max: int) -> npt.NDArray[np.float64]:
    """I_n = int_0^1 x^n e^(x-1) dx を漸化式 I_n = 1 - n I_{n-1} で前向きに計算する.

    Args:
        n_max: 計算する最大の n。

    Returns:
        I_0, I_1, ..., I_{n_max} の計算値の配列。
    """
    values = np.empty(n_max + 1)
    values[0] = 1.0 - math.exp(-1.0)  # I_0 = 1 - 1/e（ここに丸め誤差が入る）
    for n in range(1, n_max + 1):
        values[n] = 1.0 - n * values[n - 1]  # 前の誤差が n 倍される
    return values


def reference_values(n_max: int) -> npt.NDArray[np.float64]:
    """数値積分（scipy.integrate.quad）で I_n の基準値を求める.

    Args:
        n_max: 計算する最大の n。

    Returns:
        I_0, I_1, ..., I_{n_max} の基準値の配列。
    """
    return np.array([integrate.quad(lambda x, n=n: x**n * math.exp(x - 1.0), 0.0, 1.0)[0]
                     for n in range(n_max + 1)])


def main() -> None:
    """前向きの漸化式の結果と基準値を比べる."""
    n_max = 20
    forward = forward_recurrence(n_max)
    reference = reference_values(n_max)
    print(f"{'n':>3s} {'forward':>14s} {'reference':>14s} {'error':>11s} {'n! * u':>11s}")
    u = np.finfo(float).eps / 2
    for n in range(0, n_max + 1, 2):
        error = abs(forward[n] - reference[n])
        print(f"{n:3d} {forward[n]:14.6e} {reference[n]:14.6e} {error:11.3e} {math.factorial(n) * u:11.3e}")


if __name__ == "__main__":
    main()
