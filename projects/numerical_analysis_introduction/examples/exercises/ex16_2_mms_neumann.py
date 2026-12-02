"""問 16.2 の解答: ノイマン境界条件の 2 通りの離散化を製造解の方法で検証する."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

# 問題: -u'' = f（0 < x < 1）、u(0) = 0、u'(1) = beta
# 製造解 u(x) = e^x sin(πx) から f と beta を作る。


def u_exact(x: FloatArray) -> FloatArray:
    """製造解 u(x) = e^x sin(πx)."""
    return np.exp(x) * np.sin(np.pi * x)


def f_source(x: FloatArray) -> FloatArray:
    """右辺 f = -u'' = -e^x ((1 - π^2) sin(πx) + 2π cos(πx))."""
    return -np.exp(x) * ((1.0 - np.pi**2) * np.sin(np.pi * x) + 2.0 * np.pi * np.cos(np.pi * x))


BETA = float(np.e * (np.sin(np.pi) + np.pi * np.cos(np.pi)))  # u'(1) = e (sin π + π cos π) = -π e


def solve(n: int, ghost: bool) -> tuple[FloatArray, FloatArray]:
    """格子点 x_i = i h（i = 1, ..., n、h = 1/n、x_n = 1 が右端）で解く.

    Args:
        n: 未知数の数。
        ghost: True なら仮想点による 2 次精度の境界条件、False なら片側差分による 1 次精度の境界条件。

    Returns:
        (格子点の座標, 数値解) の組。
    """
    h = 1.0 / n
    x = np.linspace(h, 1.0, n)  # x_1, ..., x_n（x_n = 1）
    A = np.zeros((n, n))
    b = f_source(x).copy()
    for i in range(n - 1):
        A[i, i] = 2.0
        if i > 0:
            A[i, i - 1] = -1.0
        A[i, i + 1] = -1.0
    if ghost:
        # 仮想点 u_{n+1} = u_{n-1} + 2 h beta を消去: (2 u_n - 2 u_{n-1}) / h^2 = f_n + 2 beta / h
        A[n - 1, n - 1] = 2.0
        A[n - 1, n - 2] = -2.0
        b[n - 1] = f_source(x[-1:])[0] + 2.0 * BETA / h
        A /= h**2
    else:
        # 片側差分 (u_n - u_{n-1}) / h = beta（この行は h^2 で割らない）
        A /= h**2
        A[n - 1, :] = 0.0
        A[n - 1, n - 1] = 1.0 / h
        A[n - 1, n - 2] = -1.0 / h
        b[n - 1] = BETA
    return x, np.linalg.solve(A, b)


def main() -> None:
    """2 つの離散化の最大誤差と次数を表にする."""
    ns = [16, 32, 64, 128, 256, 512]
    print(f"{'h':>7} {'片側差分':>10} {'次数':>6} {'仮想点':>10} {'次数':>6}")
    prev: dict[bool, float] = {}
    for n in ns:
        row = f"{'1/' + str(n):>7}"
        for ghost in (False, True):
            x, u = solve(n, ghost)
            err = float(np.max(np.abs(u - u_exact(x))))
            order = f"{np.log2(prev[ghost] / err):.2f}" if ghost in prev else ""
            prev[ghost] = err
            row += f" {err:>10.3e} {order:>6}"
        print(row)


if __name__ == "__main__":
    main()
