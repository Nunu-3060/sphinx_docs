"""ロンバーグ積分（台形則の値にリチャードソン補外を繰り返す）を実装する."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
VecFunc = Callable[[Array], Array]


def romberg(f: VecFunc, a: float, b: float, levels: int) -> tuple[Array, int]:
    """ロンバーグ積分の表を作る.

    R[i, 0] は小区間の数 2^i の複合台形則、R[i, j] は h^2, ..., h^(2j) の誤差の項を
    リチャードソン補外で消した値（誤差 O(h^(2j+2))）である。刻み幅を半分にするとき、
    前の段の関数値を再利用し、新しい中点だけで関数を評価する。

    Args:
        f: 被積分関数（配列を受け取る）。
        a: 積分区間の左端。
        b: 積分区間の右端。
        levels: 表の行数。

    Returns:
        (形状 (levels, levels) の表（上三角は NaN）, 関数の評価回数) の組。
    """
    table = np.full((levels, levels), np.nan)
    h = b - a
    ends = f(np.array([a, b]))
    table[0, 0] = 0.5 * h * float(ends[0] + ends[1])
    evaluations = 2
    for i in range(1, levels):
        h *= 0.5
        # 新しく加わる点は前の段の小区間の中点だけ
        new_x = a + h * (2.0 * np.arange(2 ** (i - 1)) + 1.0)
        table[i, 0] = 0.5 * table[i - 1, 0] + h * float(np.sum(f(new_x)))
        evaluations += new_x.size
        for j in range(1, i + 1):
            r = 4.0**j
            table[i, j] = (r * table[i, j - 1] - table[i - 1, j - 1]) / (r - 1.0)
    return table, evaluations


def main() -> None:
    """滑らかな関数と、端点で滑らかでない関数でロンバーグ積分の誤差を調べる."""
    exact = math.e - 1.0
    table, evals = romberg(np.exp, 0.0, 1.0, 6)
    print("∫_0^1 e^x dx のロンバーグの表の誤差")
    for i in range(table.shape[0]):
        print(f"n = {2**i:3d}: " + " ".join(f"{abs(table[i, j] - exact):9.1e}" for j in range(i + 1)))
    print(f"関数の評価回数: {evals}")

    print()

    def sqrt_f(x: Array) -> Array:
        return np.sqrt(x)

    table, _ = romberg(sqrt_f, 0.0, 1.0, 8)
    print("∫_0^1 sqrt(x) dx（端点で導関数が発散する）の対角要素の誤差")
    for i in range(table.shape[0]):
        print(f"n = {2**i:3d}: 台形則 {abs(table[i, 0] - 2.0 / 3.0):9.1e}  補外 {abs(table[i, i] - 2.0 / 3.0):9.1e}")


if __name__ == "__main__":
    main()
