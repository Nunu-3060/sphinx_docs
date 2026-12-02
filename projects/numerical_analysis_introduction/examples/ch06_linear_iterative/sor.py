"""SOR 法で連立一次方程式を解き、緩和係数と反復回数の関係を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from sparse_poisson_matrix import poisson_matrix_2d, poisson_rhs_2d

FloatArray = npt.NDArray[np.float64]


def sor(
    A: sp.csr_array, b: FloatArray, omega: float, rtol: float = 1e-8, maxiter: int = 20000
) -> tuple[FloatArray, list[float]]:
    """SOR 法: (D + ωL) x_{k+1} = ωb - (ωU + (ω - 1)D) x_k.

    ω = 1 のときガウス・ザイデル法に一致する。

    Args:
        A: 係数行列（対角成分は非零）。
        b: 右辺のベクトル。
        omega: 緩和係数（0 < ω < 2）。
        rtol: 停止条件の相対残差 ||b - A x|| / ||b||。
        maxiter: 反復回数の上限。

    Returns:
        近似解と、各反復（初期値を含む）の相対残差のリストの組。
    """
    D = sp.diags_array(A.diagonal())
    L = sp.tril(A, k=-1)  # 狭義下三角部分
    U = sp.triu(A, k=1)  # 狭義上三角部分
    M = sp.csr_array(D + omega * L)  # 前進代入で解く下三角行列
    N = sp.csr_array(omega * U + (omega - 1.0) * D)
    x = np.zeros_like(b)
    bnorm = float(np.linalg.norm(b))
    history: list[float] = []
    for _ in range(maxiter + 1):
        history.append(float(np.linalg.norm(b - A @ x)) / bnorm)
        if history[-1] < rtol:
            break
        x = spla.spsolve_triangular(M, omega * b - N @ x, lower=True)
    return x, history


def optimal_omega(n: int) -> float:
    """2 次元ポアソン方程式（n x n の内部格子点）での SOR 法の最適な緩和係数.

    ヤコビ法の反復行列のスペクトル半径 ρ_J = cos(πh) から ω_opt = 2 / (1 + sqrt(1 - ρ_J^2)) を計算する。

    Args:
        n: 1 方向の内部の格子点の数。

    Returns:
        最適な緩和係数 ω_opt = 2 / (1 + sin(πh))。
    """
    h = 1.0 / (n + 1)
    rho_j = np.cos(np.pi * h)
    return float(2.0 / (1.0 + np.sqrt(1.0 - rho_j**2)))


def sor_iterations(n: int, omegas: FloatArray, rtol: float = 1e-8) -> list[int]:
    """緩和係数ごとに、相対残差が rtol 未満になるまでの反復回数を求める.

    Args:
        n: 1 方向の内部の格子点の数。
        omegas: 調べる緩和係数の配列。
        rtol: 停止条件の相対残差。

    Returns:
        各緩和係数での反復回数のリスト。
    """
    A = poisson_matrix_2d(n)
    b, _ = poisson_rhs_2d(n)
    counts: list[int] = []
    for omega in omegas:
        _, hist = sor(A, b, float(omega), rtol=rtol)
        counts.append(len(hist) - 1)
    return counts


def main() -> None:
    """緩和係数を変えて SOR 法の反復回数を比べる."""
    n = 32
    w_opt = optimal_omega(n)
    print(f"n = {n}（未知数 {n * n}）、最適な緩和係数 ω_opt = {w_opt:.4f}")
    omegas = np.array([1.0, 1.2, 1.4, 1.6, 1.7, 1.8, w_opt, 1.9, 1.95])
    counts = sor_iterations(n, omegas)
    print(f"{'ω':>8} {'反復回数':>8}")
    for omega, k in zip(omegas, counts):
        mark = "  ← ω_opt" if omega == w_opt else ""
        print(f"{omega:8.4f} {k:8d}{mark}")
    print()
    print(f"{'n':>4} {'ω_opt':>8} {'ガウス・ザイデル法':>18} {'SOR 法（ω_opt）':>16}")
    for n in (8, 16, 32, 64):
        A = poisson_matrix_2d(n)
        b, _ = poisson_rhs_2d(n)
        w = optimal_omega(n)
        _, h1 = sor(A, b, 1.0)
        _, h2 = sor(A, b, w)
        print(f"{n:4d} {w:8.4f} {len(h1) - 1:18d} {len(h2) - 1:16d}")


if __name__ == "__main__":
    main()
