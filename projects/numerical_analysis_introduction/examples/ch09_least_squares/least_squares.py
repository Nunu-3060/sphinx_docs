"""線形最小二乗問題を正規方程式・QR 分解・特異値分解で解き、精度を比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.linalg import solve_triangular

Array = npt.NDArray[np.float64]


def vandermonde(x: Array, degree: int) -> Array:
    """多項式近似の係数行列 A[i, j] = x_i^j（j = 0, ..., degree）を返す."""
    return np.vander(x, degree + 1, increasing=True)


def solve_normal(A: Array, b: Array) -> Array:
    """正規方程式 A^T A c = A^T b を解く（条件数が 2 乗になるので精度が落ちやすい）.

    Args:
        A: m x n の係数行列（m >= n、列フルランク）。
        b: 長さ m の右辺。

    Returns:
        最小二乗解 c。
    """
    G = A.T @ A  # グラム行列（対称正定値）
    c: Array = np.linalg.solve(G, A.T @ b)
    return c


def solve_qr(A: Array, b: Array) -> Array:
    """QR 分解 A = Q R を使い、R c = Q^T b を後退代入で解く.

    Args:
        A: m x n の係数行列（m >= n、列フルランク）。
        b: 長さ m の右辺。

    Returns:
        最小二乗解 c。
    """
    Q, R = np.linalg.qr(A)  # 既定の mode="reduced" で Q は m x n、R は n x n
    c: Array = solve_triangular(R, Q.T @ b)
    return c


def solve_svd(A: Array, b: Array) -> Array:
    """特異値分解に基づく numpy.linalg.lstsq で解く（ランク落ちにも対応する）.

    Args:
        A: m x n の係数行列。
        b: 長さ m の右辺。

    Returns:
        最小ノルムの最小二乗解 c。
    """
    c, _residuals, _rank, _sv = np.linalg.lstsq(A, b, rcond=None)
    return c


def main() -> None:
    """次数を上げたときの条件数と、3 つの解法の相対誤差を表示する."""
    m = 100
    x = np.linspace(0.0, 1.0, m)
    print("区間 [0, 1] の 100 点で多項式の係数（真値はすべて 1）を求めたときの相対誤差")
    print(f"{'次数':>4s} {'cond(A)':>10s} {'cond(A^T A)':>11s} {'正規方程式':>11s} {'QR 分解':>10s} {'lstsq':>10s}")
    for degree in range(2, 15, 2):
        A = vandermonde(x, degree)
        c_true = np.ones(degree + 1)
        b = A @ c_true  # 残差 0 のデータ（誤差はすべて計算の過程で生じる）
        row = f"{degree:4d} {np.linalg.cond(A):10.2e} {np.linalg.cond(A.T @ A):11.2e}"
        for solver in (solve_normal, solve_qr, solve_svd):
            c = solver(A, b)
            row += f" {np.linalg.norm(c - c_true) / np.linalg.norm(c_true):10.2e}"
        print(row)


if __name__ == "__main__":
    main()
