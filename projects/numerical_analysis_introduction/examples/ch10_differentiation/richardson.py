"""リチャードソン補外で中心差分の精度を段階的に上げる."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Func = Callable[[float], float]


def central_diff(f: Func, x: float, h: float) -> float:
    """中心差分で f'(x) を近似する（打ち切り誤差 O(h^2)、誤差は h の偶数乗の級数）."""
    return (f(x + h) - f(x - h)) / (2.0 * h)


def richardson_step(a_h: float, a_half: float, p: int, ratio: float = 2.0) -> float:
    """誤差が c h^p で始まる近似 A(h) と A(h/ratio) から、h^p の項を消した近似を作る.

    Args:
        a_h: 刻み幅 h での近似値 A(h)。
        a_half: 刻み幅 h/ratio での近似値。
        p: 消去する誤差の項の次数。
        ratio: 刻み幅を縮める比（通常は 2）。

    Returns:
        補外した近似値。
    """
    r = ratio**p
    return (r * a_half - a_h) / (r - 1.0)


def richardson_table(f: Func, x: float, h0: float, levels: int) -> npt.NDArray[np.float64]:
    """中心差分にリチャードソン補外を繰り返し適用した表（下三角）を作る.

    T[i, 0] は刻み幅 h0 / 2^i の中心差分、T[i, j] は h^2, h^4, ..., h^(2j) の項を消した値。
    T[i, j] の誤差は O(h^(2j+2)) である。

    Args:
        f: 微分する関数。
        x: 微分する点。
        h0: 最初の刻み幅。
        levels: 表の行数。

    Returns:
        形状 (levels, levels) の配列（上三角部分は NaN）。
    """
    table = np.full((levels, levels), np.nan)
    for i in range(levels):
        table[i, 0] = central_diff(f, x, h0 / 2**i)
        for j in range(1, i + 1):
            # 中心差分の誤差は h^2, h^4, ... の級数なので、j 列目では h^(2j) の項を消す
            table[i, j] = richardson_step(table[i - 1, j - 1], table[i, j - 1], p=2 * j)
    return table


def main() -> None:
    """f(x) = sin x の x = 1 での微分について、補外の表と誤差を表示する."""
    f = math.sin
    x = 1.0
    exact = math.cos(x)
    h0 = 0.4
    levels = 5
    table = richardson_table(f, x, h0, levels)

    print("リチャードソン補外の表の誤差 |T[i, j] - f'(1)|（f(x) = sin x）")
    print(f"{'h':>8} " + " ".join(f"{'j=' + str(j):>9}" for j in range(levels)))
    for i in range(levels):
        cells = " ".join(f"{abs(table[i, j] - exact):9.1e}" for j in range(i + 1))
        print(f"{h0 / 2**i:8.4f} {cells}")

    # 同じ精度を中心差分だけで得るには、どの程度の刻み幅が必要か
    best = abs(table[-1, -1] - exact)
    print()
    print(f"補外の最終値の誤差: {best:.1e}（関数の評価は {2 * levels} 回）")
    print(f"中心差分で到達できる最小の誤差は h ≈ 1e-5 での約 {abs(central_diff(f, x, 1e-5) - exact):.0e} である")


if __name__ == "__main__":
    main()
