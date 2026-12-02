"""逆行列を掛けて解く方法と、LU 分解で解く方法（numpy.linalg.solve）の精度を比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

from condition_bound import matrix_with_condition

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]


def compare(A: Matrix, x_true: Vector) -> tuple[float, float, float, float]:
    """b = A x_true として、逆行列による解と solve による解の誤差と残差を求める.

    Args:
        A: 係数行列。
        x_true: 真の解。

    Returns:
        (逆行列の相対誤差, solve の相対誤差, 逆行列の相対残差, solve の相対残差)。
        相対残差は ||b - A x|| / (||A|| ||x||)（後退誤差の目安）で測る。
    """
    b = A @ x_true
    x_inv = np.linalg.inv(A) @ b
    x_sol = np.linalg.solve(A, b)
    norm_a = np.linalg.norm(A, 2)

    def rel_err(x: Vector) -> float:
        return float(np.linalg.norm(x - x_true) / np.linalg.norm(x_true))

    def rel_res(x: Vector) -> float:
        return float(np.linalg.norm(b - A @ x) / (norm_a * np.linalg.norm(x)))

    return rel_err(x_inv), rel_err(x_sol), rel_res(x_inv), rel_res(x_sol)


def main() -> None:
    """条件数を変えた行列で、2 つの方法の誤差と残差を比べる."""
    rng = np.random.default_rng(2)
    n = 200
    print(f"n = {n}、各条件数で 5 個の行列の平均")
    print("  κ(A)      相対誤差(inv)  相対誤差(solve)  相対残差(inv)  相対残差(solve)")
    for e in range(2, 15, 3):
        kappa = 10.0**e
        rows = []
        for _ in range(5):
            A = matrix_with_condition(n, kappa, rng)
            rows.append(compare(A, rng.standard_normal(n)))
        m = np.mean(np.array(rows), axis=0)
        print(f"  1e{e:+03d}    {m[0]:.3e}      {m[1]:.3e}        {m[2]:.3e}      {m[3]:.3e}")
    print()
    print("演算回数の目安（n が大きいとき、加減乗除の回数）")
    print("  LU 分解 + 前進・後退代入:      2n^3/3 + 2n^2")
    print("  逆行列（LU 分解 + n 本の代入） + 行列ベクトル積: 2n^3 + 2n^2")
    print(f"  n = {n}: {2 * n**3 / 3 + 2 * n**2:.3e} 回 と {2 * n**3 + 2 * n**2:.3e} 回")


if __name__ == "__main__":
    main()
