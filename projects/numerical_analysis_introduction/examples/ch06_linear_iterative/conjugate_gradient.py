"""最急降下法・共役勾配法・前処理付き共役勾配法で対称正定値の連立一次方程式を解く."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from sparse_poisson_matrix import poisson_matrix_2d, poisson_rhs_2d

FloatArray = npt.NDArray[np.float64]
Matrix = sp.csr_array | FloatArray  # 疎行列でも密行列でも A @ x が計算できればよい
Preconditioner = Callable[[FloatArray], FloatArray]  # r から z = M^{-1} r を計算する関数


@dataclass
class IterationResult:
    """反復法の結果.

    Attributes:
        x: 近似解。
        residuals: 各反復（初期値を含む）の相対残差 ||b - A x_k|| / ||b||。
        iterates: 各反復の近似解（store_iterates=True のときだけ記録する）。
    """

    x: FloatArray
    residuals: list[float]
    iterates: list[FloatArray] = field(default_factory=list)


def steepest_descent(
    A: Matrix, b: FloatArray, x0: FloatArray | None = None, rtol: float = 1e-8, maxiter: int = 100000,
    store_iterates: bool = False,
) -> IterationResult:
    """最急降下法（厳密な直線探索つき）で A x = b を解く.

    Args:
        A: 対称正定値行列。
        b: 右辺のベクトル。
        x0: 初期値（None なら零ベクトル）。
        rtol: 停止条件の相対残差。
        maxiter: 反復回数の上限。
        store_iterates: True なら各反復の近似解を記録する。

    Returns:
        近似解・相対残差の履歴などをまとめた IterationResult。
    """
    x = np.zeros_like(b) if x0 is None else x0.astype(np.float64)
    bnorm = float(np.linalg.norm(b))
    r = b - A @ x  # 残差 = 2 次形式の勾配の符号を反転したもの
    result = IterationResult(x, [float(np.linalg.norm(r)) / bnorm])
    if store_iterates:
        result.iterates.append(x.copy())
    for _ in range(maxiter):
        if result.residuals[-1] < rtol:
            break
        Ar = A @ r
        alpha = float(r @ r) / float(r @ Ar)  # 直線 x + α r 上で 2 次形式を最小にする α
        x = x + alpha * r
        r = r - alpha * Ar
        result.residuals.append(float(np.linalg.norm(r)) / bnorm)
        if store_iterates:
            result.iterates.append(x.copy())
    result.x = x
    return result


def conjugate_gradient(
    A: Matrix, b: FloatArray, x0: FloatArray | None = None, rtol: float = 1e-8, maxiter: int | None = None,
    M_inv: Preconditioner | None = None, store_iterates: bool = False,
) -> IterationResult:
    """（前処理付き）共役勾配法で A x = b を解く.

    Args:
        A: 対称正定値行列。
        b: 右辺のベクトル。
        x0: 初期値（None なら零ベクトル）。
        rtol: 停止条件の相対残差 ||b - A x_k|| / ||b||。
        maxiter: 反復回数の上限（None なら未知数の数の 10 倍）。
        M_inv: 前処理（z = M^{-1} r を返す関数）。None なら前処理なし。
        store_iterates: True なら各反復の近似解を記録する。

    Returns:
        近似解・相対残差の履歴などをまとめた IterationResult。
    """
    x = np.zeros_like(b) if x0 is None else x0.astype(np.float64)
    maxiter = 10 * len(b) if maxiter is None else maxiter
    bnorm = float(np.linalg.norm(b))
    r = b - A @ x
    z = r if M_inv is None else M_inv(r)
    p = z.copy()  # 最初の探索方向は（前処理した）残差
    rz = float(r @ z)
    result = IterationResult(x, [float(np.linalg.norm(r)) / bnorm])
    if store_iterates:
        result.iterates.append(x.copy())
    for _ in range(maxiter):
        if result.residuals[-1] < rtol:
            break
        Ap = A @ p  # 行列とベクトルの積は 1 反復に 1 回だけ
        alpha = rz / float(p @ Ap)  # 方向 p に沿った厳密な直線探索
        x = x + alpha * p
        r = r - alpha * Ap
        z = r if M_inv is None else M_inv(r)
        rz_new = float(r @ z)
        beta = rz_new / rz  # 新しい方向を前の方向と A 共役にする係数
        p = z + beta * p
        rz = rz_new
        result.residuals.append(float(np.linalg.norm(r)) / bnorm)
        if store_iterates:
            result.iterates.append(x.copy())
    result.x = x
    return result


def ssor_preconditioner(A: sp.csr_array, omega: float = 1.0) -> Preconditioner:
    """SSOR 前処理 M = ω/(2-ω) (D/ω + L) (D/ω)^{-1} (D/ω + U) の z = M^{-1} r を返す関数を作る.

    対称行列では U = L^T なので M も対称正定値になり、共役勾配法の前処理に使える。

    Args:
        A: 対称正定値の疎行列。
        omega: 緩和係数（0 < ω < 2）。ω = 1 は対称ガウス・ザイデル前処理。

    Returns:
        r を受け取り z = M^{-1} r を返す関数。
    """
    d = A.diagonal()
    D = sp.diags_array(d / omega)
    lower = sp.csr_array(D + sp.tril(A, k=-1))  # D/ω + L
    upper = sp.csr_array(D + sp.triu(A, k=1))  # D/ω + U

    def apply(r: FloatArray) -> FloatArray:
        y = spla.spsolve_triangular(lower, r, lower=True)  # 前進代入
        y = (d / omega) * y
        z = spla.spsolve_triangular(upper, y, lower=False)  # 後退代入
        return np.asarray((2.0 - omega) / omega * z, dtype=np.float64)

    return apply


def jacobi_preconditioner(A: sp.csr_array) -> Preconditioner:
    """ヤコビ前処理（対角スケーリング）M = D の z = M^{-1} r を返す関数を作る.

    Args:
        A: 対角成分が正の対称行列。

    Returns:
        r を受け取り z = D^{-1} r を返す関数。
    """
    d = A.diagonal()

    def apply(r: FloatArray) -> FloatArray:
        return np.asarray(r / d, dtype=np.float64)

    return apply


def main() -> None:
    """2 次元ポアソン方程式で最急降下法・共役勾配法・前処理付き共役勾配法を比べる."""
    n = 32
    A = poisson_matrix_2d(n)
    b, u_exact = poisson_rhs_2d(n)
    u_direct = spla.spsolve(A.tocsc(), b)
    print(f"n = {n}（未知数 {n * n}）、停止条件: 相対残差 < 1e-8")
    print(f"{'反復回数':>8} {'直接法の解との差':>16}  手法")
    runs = [
        ("最急降下法", steepest_descent(A, b)),
        ("共役勾配法", conjugate_gradient(A, b)),
        ("ヤコビ前処理付き", conjugate_gradient(A, b, M_inv=jacobi_preconditioner(A))),
        ("SSOR 前処理付き（ω=1）", conjugate_gradient(A, b, M_inv=ssor_preconditioner(A, 1.0))),
        ("SSOR 前処理付き（ω=1.5）", conjugate_gradient(A, b, M_inv=ssor_preconditioner(A, 1.5))),
    ]
    for name, res in runs:
        diff = float(np.max(np.abs(res.x - u_direct)))
        print(f"{len(res.residuals) - 1:8d} {diff:16.3e}  {name}")
    print()
    # 離散化の誤差（差分方程式の解と微分方程式の解の差）は反復法の誤差よりずっと大きい
    print(f"直接法の解と微分方程式の厳密解の差（最大値）: {np.max(np.abs(u_direct - u_exact)):.3e}")

    # SciPy の共役勾配法（キーワードは rtol）。反復回数はコールバックで数える
    count = 0

    def callback(xk: FloatArray) -> None:
        nonlocal count
        count += 1

    x, info = spla.cg(A, b, rtol=1e-8, callback=callback)
    print(f"scipy.sparse.linalg.cg: info = {info}、反復回数 {count}、"
          f"相対残差 {np.linalg.norm(b - A @ x) / np.linalg.norm(b):.3e}")


if __name__ == "__main__":
    main()
