"""ヒルベルト行列の連立一次方程式で、前進誤差・後退誤差・条件数の関係を確かめる."""

from __future__ import annotations

from fractions import Fraction

import numpy as np
import numpy.typing as npt
from scipy.linalg import hilbert


def solve_exact(A: npt.NDArray[np.float64], b: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """行列と右辺を有理数（Fraction）に直し、ガウスの消去法で厳密に解く.

    配列に格納された浮動小数点数をそのまま厳密な値として扱うので、
    得られる解は「計算機に格納された問題」の厳密解である（最後に倍精度に丸める）。

    Args:
        A: 正則な正方行列。
        b: 右辺のベクトル。

    Returns:
        厳密解を倍精度に丸めたベクトル。
    """
    n = len(b)
    M = [[Fraction(float(A[i, j])) for j in range(n)] + [Fraction(float(b[i]))] for i in range(n)]
    for k in range(n):
        p = next(i for i in range(k, n) if M[i][k] != 0)  # 0 でないピボットを探す
        M[k], M[p] = M[p], M[k]
        for i in range(k + 1, n):
            m = M[i][k] / M[k][k]
            M[i] = [M[i][j] - m * M[k][j] for j in range(n + 1)]
    x = [Fraction(0)] * n
    for i in reversed(range(n)):
        x[i] = (M[i][n] - sum(M[i][j] * x[j] for j in range(i + 1, n))) / M[i][i]
    return np.array([float(v) for v in x])


def residual_exact(A: npt.NDArray[np.float64], b: npt.NDArray[np.float64],
                   x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """残差 b - A x を有理数で厳密に計算する（残差の計算自体の丸め誤差を除くため）.

    Args:
        A: 行列。
        b: 右辺のベクトル。
        x: 近似解。

    Returns:
        厳密な残差を倍精度に丸めたベクトル。
    """
    n = len(b)
    r = [Fraction(float(b[i])) - sum(Fraction(float(A[i, j])) * Fraction(float(x[j])) for j in range(n))
         for i in range(n)]
    return np.array([float(v) for v in r])


def errors_for_hilbert(n: int) -> tuple[float, float, float]:
    """n 次のヒルベルト行列 A について A x = b を解き、誤差を調べる.

    b = A (1, ..., 1)^T を計算してから np.linalg.solve で解き、
    格納された A, b に対する厳密解と比べる。残差も厳密に計算する。ノルムはすべて 2 ノルム。

    Args:
        n: 行列の次数。

    Returns:
        (条件数 cond(A), 前進誤差 ||x_hat - x|| / ||x||, 後退誤差 ||b - A x_hat|| / (||A|| ||x_hat||))。
    """
    A = hilbert(n)
    b = A @ np.ones(n)
    x = solve_exact(A, b)
    x_hat = np.linalg.solve(A, b)
    forward = float(np.linalg.norm(x_hat - x) / np.linalg.norm(x))
    backward = float(np.linalg.norm(residual_exact(A, b, x_hat)) / (np.linalg.norm(A, 2) * np.linalg.norm(x_hat)))
    return float(np.linalg.cond(A)), forward, backward


def main() -> None:
    """次数を変えて誤差を表示する."""
    print(f"{'n':>3s} {'cond(A)':>11s} {'forward':>11s} {'backward':>11s} {'cond*backward':>14s}")
    for n in [2, 4, 6, 8, 10, 12]:
        kappa, forward, backward = errors_for_hilbert(n)
        print(f"{n:3d} {kappa:11.3e} {forward:11.3e} {backward:11.3e} {kappa * backward:14.3e}")


if __name__ == "__main__":
    main()
