"""三重対角行列の連立一次方程式をトーマス法で O(n) の計算量で解く."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.linalg

Vector = npt.NDArray[np.float64]


def thomas(a: Vector, b: Vector, c: Vector, d: Vector) -> Vector:
    """三重対角行列の連立一次方程式をトーマス法（ピボット選択なしの LU 分解）で解く.

    解く方程式は、i = 0, ..., n-1 について
    a_{i-1} x_{i-1} + b_i x_i + c_i x_{i+1} = d_i（ただし a_{-1} = c_{n-1} = 0 とみなす）。

    Args:
        a: 対角の 1 つ下（下副対角）の成分（長さ n-1）。
        b: 対角成分（長さ n）。
        c: 対角の 1 つ上（上副対角）の成分（長さ n-1）。
        d: 右辺（長さ n）。

    Returns:
        解 x（長さ n）。

    Raises:
        ZeroDivisionError: 消去の途中でピボットが 0 になった場合。
    """
    n = len(b)
    cp = np.zeros(n - 1)  # 消去後の上副対角（対角を 1 に正規化した値）
    dp = np.zeros(n)  # 消去後の右辺
    # 前進消去: 対角成分を 1 にしながら、下副対角を消す
    denom = b[0]
    if denom == 0.0:
        raise ZeroDivisionError("第 0 段のピボットが 0 になった。")
    if n > 1:
        cp[0] = c[0] / denom
    dp[0] = d[0] / denom
    for i in range(1, n):
        denom = b[i] - a[i - 1] * cp[i - 1]
        if denom == 0.0:
            raise ZeroDivisionError(f"第 {i} 段のピボットが 0 になった。")
        if i < n - 1:
            cp[i] = c[i] / denom
        dp[i] = (d[i] - a[i - 1] * dp[i - 1]) / denom
    # 後退代入
    x = np.zeros(n)
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def main() -> None:
    """-x_{i-1} + 2 x_i - x_{i+1} = h^2 の形の方程式を解き、SciPy の solve_banded と比べる."""
    for n in (10, 1000, 100000):
        h = 1.0 / (n + 1)
        a = -np.ones(n - 1)
        b = 2.0 * np.ones(n)
        c = -np.ones(n - 1)
        d = h * h * np.ones(n)
        x = thomas(a, b, c, d)
        # solve_banded 用の帯行列の格納形式（上副対角・対角・下副対角の 3 行）
        ab = np.zeros((3, n))
        ab[0, 1:] = c
        ab[1, :] = b
        ab[2, :-1] = a
        x_ref = scipy.linalg.solve_banded((1, 1), ab, d)
        # この方程式は -u'' = 1, u(0) = u(1) = 0 の差分近似で、厳密解 u = t(1 - t)/2 と格子点で一致する
        t = h * np.arange(1, n + 1)
        u = t * (1.0 - t) / 2.0
        print(
            f"n = {n:6d}: ||x - x_solve_banded||_inf = {np.max(np.abs(x - x_ref)):.3e}, "
            f"||x - u||_inf = {np.max(np.abs(x - u)):.3e}"
        )


if __name__ == "__main__":
    main()
