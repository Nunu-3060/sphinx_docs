"""対称正定値行列をコレスキー分解し、連立一次方程式を解く."""

from __future__ import annotations

import math

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]


def cholesky(A: Matrix) -> Matrix:
    """対称正定値行列 A のコレスキー分解 A = L L^T を求める.

    Args:
        A: 対称正定値行列（n x n）。下三角部分だけを使う。

    Returns:
        対角成分が正の下三角行列 L。

    Raises:
        ValueError: A が正定値でない（平方根の中身が正でない）場合。
    """
    n = A.shape[0]
    L = np.zeros((n, n))
    for j in range(n):
        # l_jj = sqrt(a_jj - Σ_{k<j} l_jk^2)
        s = A[j, j] - L[j, :j] @ L[j, :j]
        if s <= 0.0:
            raise ValueError(f"第 {j} 段で a_jj - Σ l_jk^2 = {s:.3e} <= 0 となった（正定値でない）。")
        L[j, j] = math.sqrt(s)
        # l_ij = (a_ij - Σ_{k<j} l_ik l_jk) / l_jj  (i > j)
        L[j + 1:, j] = (A[j + 1:, j] - L[j + 1:, :j] @ L[j, :j]) / L[j, j]
    return L


def cholesky_solve(L: Matrix, b: Vector) -> Vector:
    """コレスキー分解 A = L L^T を使って A x = b を解く.

    L y = b を前進代入で、L^T x = y を後退代入で解く。

    Args:
        L: cholesky が返した下三角行列。
        b: 右辺のベクトル。

    Returns:
        解 x。
    """
    n = len(b)
    y = np.zeros(n)
    for i in range(n):
        y[i] = (b[i] - L[i, :i] @ y[:i]) / L[i, i]
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        x[i] = (y[i] - L[i + 1:, i] @ x[i + 1:]) / L[i, i]
    return x


def main() -> None:
    """三重対角の対称正定値行列と、正定値でない行列で試す."""
    n = 5
    # 対角に 2、隣に -1 が並ぶ行列（13 章・14 章の差分法で現れる形）
    A = 2.0 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)
    L = cholesky(A)
    np.set_printoptions(precision=4, suppress=True)
    print("A =")
    print(A)
    print("L =")
    print(L)
    print(f"||A - L L^T||_max = {np.max(np.abs(A - L @ L.T)):.3e}")
    print(f"numpy.linalg.cholesky との差 = {np.max(np.abs(L - np.linalg.cholesky(A))):.3e}")
    b = np.ones(n)
    x = cholesky_solve(L, b)
    print("A x = (1, ..., 1) の解:", x)
    print(f"残差 ||b - A x||_inf = {np.max(np.abs(b - A @ x)):.3e}")
    print()

    # 対称だが正定値でない行列（固有値に負のものがある）
    B = np.array([[1.0, 2.0], [2.0, 1.0]])
    print("B = [[1, 2], [2, 1]] の固有値:", np.linalg.eigvalsh(B))
    try:
        cholesky(B)
    except ValueError as error:
        print("cholesky(B):", error)


if __name__ == "__main__":
    main()
