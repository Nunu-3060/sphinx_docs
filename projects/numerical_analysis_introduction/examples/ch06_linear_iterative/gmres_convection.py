"""非対称な連立一次方程式（移流拡散方程式の差分）を GMRES 法で解く."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
import scipy.sparse.linalg as spla

from sparse_poisson_matrix import poisson_matrix_2d

FloatArray = npt.NDArray[np.float64]


def convection_diffusion_matrix(n: int, beta: float) -> sp.csr_array:
    """-Δu + β (∂u/∂x + ∂u/∂y) の差分の係数行列を作る（移流項は中心差分）.

    Args:
        n: 1 方向の内部の格子点の数。
        beta: 移流の速さ。β が大きいほど行列の非対称性が強くなる。

    Returns:
        (n*n) x (n*n) の非対称な疎行列（CSR 形式）。
    """
    h = 1.0 / (n + 1)
    C = sp.diags_array([[-1.0] * (n - 1), [1.0] * (n - 1)], offsets=[-1, 1])  # 1 次元の中心差分 × 2h
    In = sp.eye_array(n)
    Dx = (sp.kron(In, C) + sp.kron(C, In)) / (2.0 * h)  # ∂/∂x + ∂/∂y の差分
    return sp.csr_array(poisson_matrix_2d(n) + beta * Dx)


def solve_with_gmres(
    A: sp.csr_array, b: FloatArray, M: spla.LinearOperator | None = None, restart: int = 20
) -> tuple[FloatArray, int, list[float]]:
    """scipy.sparse.linalg.gmres で解き、反復回数と残差の履歴を返す.

    Args:
        A: 係数行列。
        b: 右辺のベクトル。
        M: 前処理（M^{-1} を表す LinearOperator）。None なら前処理なし。
        restart: リスタートまでの反復回数（クリロフ部分空間の次元の上限）。

    Returns:
        近似解、終了コード info（0 なら収束）、各反復の（前処理した）相対残差のリストの組。
    """
    history: list[float] = []

    def callback(pr_norm: float) -> None:
        history.append(float(pr_norm))  # callback_type="pr_norm" では相対残差が渡される

    x, info = spla.gmres(A, b, rtol=1e-8, restart=restart, maxiter=200, M=M,
                         callback=callback, callback_type="pr_norm")
    return np.asarray(x, dtype=np.float64), int(info), history


def ilu_preconditioner(A: sp.csr_array, drop_tol: float = 1e-3) -> spla.LinearOperator:
    """不完全 LU 分解（scipy.sparse.linalg.spilu）による前処理を作る.

    Args:
        A: 係数行列。
        drop_tol: この値より小さい要素を捨てる（大きいほど疎で粗い近似）。

    Returns:
        z = (LU)^{-1} r を計算する LinearOperator。
    """
    ilu = spla.spilu(A.tocsc(), drop_tol=drop_tol, fill_factor=10)
    return spla.LinearOperator(A.shape, matvec=ilu.solve, dtype=np.float64)


def main() -> None:
    """前処理の有無で GMRES 法の反復回数を比べる."""
    n = 64
    beta = 50.0
    A = convection_diffusion_matrix(n, beta)
    asym = spla.norm(A - A.T) / spla.norm(A)
    print(f"n = {n}（未知数 {n * n}）、β = {beta}、||A - A^T||_F / ||A||_F = {asym:.3f}")
    b = np.ones(n * n)
    x_direct = spla.spsolve(A.tocsc(), b)
    bnorm = float(np.linalg.norm(b))

    print(f"A の非零要素の数: {A.nnz}")
    configs: list[tuple[str, spla.LinearOperator | None, int]] = [
        ("GMRES（前処理なし、restart=20）", None, 20),
        ("GMRES（前処理なし、restart=200）", None, 200),
    ]
    for drop_tol in (1e-1, 1e-2):
        ilu = spla.spilu(A.tocsc(), drop_tol=drop_tol, fill_factor=10)
        print(f"drop_tol = {drop_tol:.0e} の ILU の L と U の非零要素の数: {ilu.L.nnz + ilu.U.nnz}")
        configs.append((f"GMRES（ILU 前処理 drop_tol={drop_tol:.0e}、restart=20）", ilu_preconditioner(A, drop_tol), 20))
    print(f"{'反復回数':>8} {'info':>5} {'相対残差':>10} {'直接法の解との差':>16}  手法")
    for name, M, restart in configs:
        x, info, hist = solve_with_gmres(A, b, M=M, restart=restart)
        res = float(np.linalg.norm(b - A @ x)) / bnorm
        print(f"{len(hist):8d} {info:5d} {res:10.3e} {np.max(np.abs(x - x_direct)):16.3e}  {name}")

    # 対称でない行列に共役勾配法を使うと、収束は保証されない
    x, info = spla.cg(A, b, rtol=1e-8, maxiter=2000)
    res = float(np.linalg.norm(b - A @ x)) / bnorm
    print(f"{2000 if info > 0 else '-':>8} {info:5d} {res:10.3e} {np.max(np.abs(x - x_direct)):16.3e}  "
          "共役勾配法（対称でない行列に誤用）")


if __name__ == "__main__":
    main()
