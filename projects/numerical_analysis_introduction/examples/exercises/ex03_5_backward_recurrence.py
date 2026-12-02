"""問 3.5 の解答: 漸化式 I_n = 1 - n I_{n-1} を後ろ向きに使って I_n を安定に計算する."""

from __future__ import annotations

import math

from scipy import integrate


def backward_recurrence(n_target: int, n_start: int) -> float:
    """I_{n-1} = (1 - I_n) / n を n_start から n_target まで後ろ向きに計算する.

    出発値 I_{n_start} は 0 とおく（真値との差は 1 ステップごとに 1/n 倍に縮む）。

    Args:
        n_target: 求めたい I_n の添字。
        n_start: 後ろ向きの計算を始める添字（n_target より大きい）。

    Returns:
        I_{n_target} の近似値。
    """
    value = 0.0  # I_{n_start} の大まかな近似（真値は 1 / (n_start + 1) 程度）
    for n in range(n_start, n_target, -1):
        value = (1.0 - value) / n  # I_{n-1} = (1 - I_n) / n
    return value


def forward_recurrence(n_target: int) -> float:
    """比較のため、前向きの漸化式で I_{n_target} を計算する."""
    value = 1.0 - math.exp(-1.0)
    for n in range(1, n_target + 1):
        value = 1.0 - n * value
    return value


def main() -> None:
    """I_20 を前向き・後ろ向きの漸化式と数値積分で求めて比べる."""
    n = 20
    reference = integrate.quad(lambda x: x**n * math.exp(x - 1.0), 0.0, 1.0)[0]
    print(f"数値積分（quad）       I_{n} = {reference:.16e}")
    print(f"前向きの漸化式         I_{n} = {forward_recurrence(n):.16e}")
    for n_start in [25, 30, 40]:
        value = backward_recurrence(n, n_start)
        print(f"後ろ向き (N = {n_start:2d} から)  I_{n} = {value:.16e}  誤差 {abs(value - reference):.3e}")


if __name__ == "__main__":
    main()
