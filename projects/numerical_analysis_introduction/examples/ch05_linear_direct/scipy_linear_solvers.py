"""NumPy と SciPy の関数で連立一次方程式を解く（solve・lu_factor・cho_factor・solve_banded）."""

from __future__ import annotations

import numpy as np
import scipy.linalg


def main() -> None:
    """行列の性質に応じた関数で同じ方程式を解き、結果を比べる."""
    rng = np.random.default_rng(3)
    n = 6
    # 対角に 4、隣に -1 が並ぶ三重対角行列（対称正定値）
    A = 4.0 * np.eye(n) - np.eye(n, k=1) - np.eye(n, k=-1)
    b = rng.standard_normal(n)

    # 1. 一般の行列: numpy.linalg.solve（内部で LAPACK の LU 分解 gesv を使う）
    x1 = np.linalg.solve(A, b)

    # 2. 同じ行列で右辺を何度も変える: lu_factor で 1 回分解し、lu_solve を繰り返す
    lu_piv = scipy.linalg.lu_factor(A)
    x2 = scipy.linalg.lu_solve(lu_piv, b)
    B = rng.standard_normal((n, 3))  # 右辺を 3 本まとめて解くこともできる
    X = scipy.linalg.lu_solve(lu_piv, B)

    # 3. 対称正定値行列: cho_factor と cho_solve（LU 分解の約半分の計算量）
    c_low = scipy.linalg.cho_factor(A)
    x3 = scipy.linalg.cho_solve(c_low, b)

    # 4. 帯行列（ここでは三重対角）: solve_banded に帯の部分だけを渡す（O(n) の計算量）
    ab = np.zeros((3, n))
    ab[0, 1:] = np.diag(A, 1)  # 上副対角
    ab[1, :] = np.diag(A)  # 対角
    ab[2, :-1] = np.diag(A, -1)  # 下副対角
    x4 = scipy.linalg.solve_banded((1, 1), ab, b)

    # 5. scipy.linalg.solve に行列の性質を伝える
    x5 = scipy.linalg.solve(A, b, assume_a="positive definite")

    print("x (numpy.linalg.solve):", np.array2string(x1, precision=6))
    for name, x in [("lu_factor/lu_solve", x2), ("cho_factor/cho_solve", x3), ("solve_banded", x4),
                    ("solve(assume_a=...)", x5)]:
        print(f"{name:22s} と solve の差 ||Δx||_inf = {np.max(np.abs(x - x1)):.3e}")
    print(f"右辺 3 本の残差 ||B - A X||_max = {np.max(np.abs(B - A @ X)):.3e}")
    print(f"条件数 cond(A) = {np.linalg.cond(A):.4f}")


if __name__ == "__main__":
    main()
