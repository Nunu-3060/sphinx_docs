"""部分ピボット選択付きの LU 分解で連立一次方程式を解き、行列式を求める."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.linalg

from gauss_elimination import back_substitution

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]
Permutation = npt.NDArray[np.intp]


def lu_decompose(A: Matrix) -> tuple[Permutation, Matrix, Matrix]:
    """部分ピボット選択付きの LU 分解 P A = L U を求める.

    Args:
        A: 正則な正方行列（n x n）。

    Returns:
        行の並び perm（P A は A[perm] に等しい）、単位下三角行列 L、上三角行列 U。

    Raises:
        ZeroDivisionError: 行列が（数値的に）特異でピボットが 0 になった場合。
    """
    U = np.array(A, dtype=np.float64)
    n = U.shape[0]
    L = np.eye(n)
    perm = np.arange(n)
    for k in range(n - 1):
        p = k + int(np.argmax(np.abs(U[k:, k])))
        if p != k:
            # U の行、perm、L の確定済みの部分（第 k 列より左）を入れ替える
            U[[k, p], :] = U[[p, k], :]
            perm[[k, p]] = perm[[p, k]]
            L[[k, p], :k] = L[[p, k], :k]
        if U[k, k] == 0.0:
            raise ZeroDivisionError("行列が特異である。")
        # 乗数を L に記録し、k 行目より下の行から k 行目の倍数を引く（ベクトル化した前進消去）
        L[k + 1:, k] = U[k + 1:, k] / U[k, k]
        U[k + 1:, k:] -= np.outer(L[k + 1:, k], U[k, k:])
    return perm, L, np.triu(U)


def forward_substitution(L: Matrix, b: Vector) -> Vector:
    """単位下三角行列 L について L y = b を前進代入で解く.

    Args:
        L: 対角成分が 1 の下三角行列（n x n）。
        b: 右辺のベクトル（長さ n）。

    Returns:
        解 y。
    """
    n = len(b)
    y = np.zeros(n)
    for i in range(n):
        y[i] = b[i] - L[i, :i] @ y[:i]
    return y


def lu_solve(perm: Permutation, L: Matrix, U: Matrix, b: Vector) -> Vector:
    """LU 分解の結果を使って A x = b を解く（O(n^2) の計算量）.

    Args:
        perm: lu_decompose が返した行の並び。
        L: 単位下三角行列。
        U: 上三角行列。
        b: 右辺のベクトル。

    Returns:
        解 x。
    """
    y = forward_substitution(L, b[perm])  # L y = P b
    return back_substitution(U, y)  # U x = y


def permutation_sign(perm: Permutation) -> int:
    """置換の符号（偶置換なら +1、奇置換なら -1）を返す."""
    sign = 1
    seen = np.zeros(len(perm), dtype=bool)
    for start in range(len(perm)):
        # 長さ m の巡回置換は m - 1 回の互換に分解できる
        length = 0
        j = start
        while not seen[j]:
            seen[j] = True
            j = int(perm[j])
            length += 1
        if length > 0 and length % 2 == 0:
            sign = -sign
    return sign


def lu_det(perm: Permutation, U: Matrix) -> float:
    """LU 分解の結果から行列式 det(A) = sign(P) * Π u_ii を求める."""
    return float(permutation_sign(perm) * np.prod(np.diag(U)))


def main() -> None:
    """LU 分解の検証、複数の右辺の解法、行列式の計算を行う."""
    rng = np.random.default_rng(0)
    A = np.array([[2.0, 1.0, 1.0], [4.0, -6.0, 0.0], [-2.0, 7.0, 2.0]])
    perm, L, U = lu_decompose(A)
    np.set_printoptions(precision=4, suppress=True)
    print("行の並び perm:", perm)
    print("L =")
    print(L)
    print("U =")
    print(U)
    print(f"||P A - L U||_max = {np.max(np.abs(A[perm] - L @ U)):.3e}")
    print()

    # 1 回分解すれば、右辺ごとに O(n^2) で解ける
    B = np.array([[5.0, 1.0, 0.0], [-2.0, 0.0, 1.0], [9.0, 0.0, 0.0]])
    print("右辺を 3 本変えて解く（列ごとに lu_solve）")
    for j in range(B.shape[1]):
        x = lu_solve(perm, L, U, B[:, j])
        print(f"  b = {B[:, j]} -> x = {x}")
    print()

    print(f"det(A): LU から {lu_det(perm, U):.6f}, numpy.linalg.det {np.linalg.det(A):.6f}")
    print()

    # 大きめのランダム行列で SciPy と比べる
    n = 200
    A2 = rng.standard_normal((n, n))
    b2 = rng.standard_normal(n)
    perm2, L2, U2 = lu_decompose(A2)
    x2 = lu_solve(perm2, L2, U2, b2)
    x_ref = scipy.linalg.lu_solve(scipy.linalg.lu_factor(A2), b2)
    print(f"n = {n} のランダム行列: ||x - x_scipy||_inf = {np.max(np.abs(x2 - x_ref)):.3e}")
    rel_res = np.linalg.norm(b2 - A2 @ x2) / (np.linalg.norm(A2, 2) * np.linalg.norm(x2))
    print(f"相対残差 ||b - A x|| / (||A|| ||x||) = {rel_res:.3e}")
    print(f"L の成分の絶対値の最大値 = {np.max(np.abs(L2)):.3f}（部分ピボット選択により 1 以下）")


if __name__ == "__main__":
    main()
