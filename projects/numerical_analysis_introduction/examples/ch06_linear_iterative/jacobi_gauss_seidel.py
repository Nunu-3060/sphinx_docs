"""ヤコビ法とガウス・ザイデル法で連立一次方程式を解く."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from sparse_poisson_matrix import poisson_matrix_2d, poisson_rhs_2d

FloatArray = npt.NDArray[np.float64]


def jacobi(A: sp.csr_array, b: FloatArray, rtol: float = 1e-8, maxiter: int = 20000) -> tuple[FloatArray, list[float]]:
    """ヤコビ法: x_{k+1} = x_k + D^{-1} (b - A x_k).

    Args:
        A: 係数行列（対角成分は非零）。
        b: 右辺のベクトル。
        rtol: 停止条件の相対残差 ||b - A x|| / ||b||。
        maxiter: 反復回数の上限。

    Returns:
        近似解と、各反復（初期値を含む）の相対残差のリストの組。
    """
    d = A.diagonal()
    x = np.zeros_like(b)
    bnorm = float(np.linalg.norm(b))
    history: list[float] = []
    for _ in range(maxiter + 1):
        r = b - A @ x
        history.append(float(np.linalg.norm(r)) / bnorm)
        if history[-1] < rtol:
            break
        x = x + r / d  # 全成分を古い値だけから同時に更新する
    return x, history


def gauss_seidel(
    A: sp.csr_array, b: FloatArray, rtol: float = 1e-8, maxiter: int = 20000
) -> tuple[FloatArray, list[float]]:
    """ガウス・ザイデル法: (D + L) x_{k+1} = b - U x_k.

    下三角部分 D + L の連立方程式を前進代入で解く。成分ごとに書いた
    gauss_seidel_componentwise と同じ計算である。

    Args:
        A: 係数行列（対角成分は非零）。
        b: 右辺のベクトル。
        rtol: 停止条件の相対残差 ||b - A x|| / ||b||。
        maxiter: 反復回数の上限。

    Returns:
        近似解と、各反復（初期値を含む）の相対残差のリストの組。
    """
    DL = sp.csr_array(sp.tril(A, k=0))  # D + L
    U = sp.csr_array(sp.triu(A, k=1))  # 狭義上三角部分
    x = np.zeros_like(b)
    bnorm = float(np.linalg.norm(b))
    history: list[float] = []
    for _ in range(maxiter + 1):
        history.append(float(np.linalg.norm(b - A @ x)) / bnorm)
        if history[-1] < rtol:
            break
        x = spla.spsolve_triangular(DL, b - U @ x, lower=True)
    return x, history


def gauss_seidel_componentwise(A: FloatArray, b: FloatArray, x: FloatArray, sweeps: int) -> FloatArray:
    """ガウス・ザイデル法を成分ごとの更新で書いたもの（小さな密行列での確認用）.

    Args:
        A: 係数行列（密行列）。
        b: 右辺のベクトル。
        x: 初期値（書き換えない）。
        sweeps: 反復回数（全成分の更新を 1 回と数える）。

    Returns:
        sweeps 回の反復後の近似解。
    """
    x = x.copy()
    n = len(b)
    for _ in range(sweeps):
        for i in range(n):
            # x[:i] は更新済みの新しい値、x[i+1:] はまだ古い値
            s = A[i, :i] @ x[:i] + A[i, i + 1:] @ x[i + 1:]
            x[i] = (b[i] - s) / A[i, i]
    return x


def main() -> None:
    """2 次元ポアソン方程式でヤコビ法とガウス・ザイデル法を比べる."""
    # 成分ごとの実装と行列の形の実装が一致することを小さな問題で確かめる
    A3 = poisson_matrix_2d(3)
    b3, _ = poisson_rhs_2d(3)
    x_comp = gauss_seidel_componentwise(A3.toarray(), b3, np.zeros_like(b3), sweeps=5)
    DL = sp.csr_array(sp.tril(A3, k=0))
    U = sp.csr_array(sp.triu(A3, k=1))
    x_mat = np.zeros_like(b3)
    for _ in range(5):
        x_mat = spla.spsolve_triangular(DL, b3 - U @ x_mat, lower=True)
    print(f"成分ごとの実装と行列の形の実装の差（5 回反復後）: {np.max(np.abs(x_comp - x_mat)):.3e}")
    print()

    print(f"{'n':>4} {'未知数 N':>9} {'ヤコビ法':>10} {'ガウス・ザイデル法':>18} {'比':>6}")
    for n in (8, 16, 32):
        A = poisson_matrix_2d(n)
        b, _ = poisson_rhs_2d(n)
        _, hj = jacobi(A, b)
        _, hg = gauss_seidel(A, b)
        kj, kg = len(hj) - 1, len(hg) - 1
        print(f"{n:4d} {n * n:9d} {kj:10d} {kg:18d} {kj / kg:6.2f}")
    print("（反復回数は相対残差が 1e-8 未満になるまでの回数）")


if __name__ == "__main__":
    main()
