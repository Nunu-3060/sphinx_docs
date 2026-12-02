"""長方形の膜の振動（ラプラシアンの固有値問題）の低い固有値を scipy.sparse.linalg.eigsh で求める."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
import scipy.sparse.linalg as spla

FloatArray = npt.NDArray[np.float64]


def rectangle_laplacian(nx: int, ny: int, h: float) -> sp.csr_array:
    """長方形の内部 nx x ny 個の格子点での -Δ の 5 点差分の行列（境界で u = 0）を作る.

    Args:
        nx: x 方向の内部の格子点の数。
        ny: y 方向の内部の格子点の数。
        h: 格子の間隔（x, y 方向で共通）。

    Returns:
        (nx*ny) x (nx*ny) の対称正定値な疎行列。格子点は x 方向を先に番号付けする。
    """
    def second_difference(n: int) -> sp.dia_array:
        return sp.diags_array([[-1.0] * (n - 1), [2.0] * n, [-1.0] * (n - 1)], offsets=[-1, 0, 1])

    A = sp.kron(sp.eye_array(ny), second_difference(nx)) + sp.kron(second_difference(ny), sp.eye_array(nx))
    return sp.csr_array(A / h**2)


def discrete_eigenvalues(nx: int, ny: int, h: float, count: int) -> FloatArray:
    """差分の行列の固有値 (4/h^2)(sin^2(jπh/(2Lx)) + sin^2(kπh/(2Ly))) を小さい順に count 個返す.

    Args:
        nx: x 方向の内部の格子点の数（Lx = (nx + 1) h）。
        ny: y 方向の内部の格子点の数（Ly = (ny + 1) h）。
        h: 格子の間隔。
        count: 返す固有値の数。

    Returns:
        小さい順の固有値の配列。
    """
    j = np.arange(1, nx + 1)
    k = np.arange(1, ny + 1)
    sx = np.sin(j * np.pi / (2 * (nx + 1))) ** 2
    sy = np.sin(k * np.pi / (2 * (ny + 1))) ** 2
    lam = 4.0 / h**2 * (sx[:, None] + sy[None, :])
    return np.asarray(np.sort(lam.ravel())[:count], dtype=np.float64)


def lowest_modes(A: sp.csr_array, count: int) -> tuple[FloatArray, FloatArray]:
    """シフト・インバート（sigma=0）で 0 に近い固有値と固有ベクトルを求める.

    Args:
        A: 対称正定値な疎行列。
        count: 求める固有値の数。

    Returns:
        小さい順の固有値と、列が固有ベクトルの行列の組。
    """
    lam, V = spla.eigsh(A, k=count, sigma=0.0, which="LM")
    order = np.argsort(lam)
    return np.asarray(lam[order], dtype=np.float64), np.asarray(V[:, order], dtype=np.float64)


def main() -> None:
    """長方形 (0, 1) x (0, 2/3) の膜の低い固有値を求め、理論値と比べる."""
    h = 1.0 / 60
    nx, ny = 59, 39  # Lx = 60h = 1、Ly = 40h = 2/3
    A = rectangle_laplacian(nx, ny, h)
    print(f"未知数 {A.shape[0]}、非零要素 {A.nnz}")
    lam, _ = lowest_modes(A, 6)
    disc = discrete_eigenvalues(nx, ny, h, 6)
    # 微分方程式の固有値 π^2 (j^2 + (k / Ly)^2) の小さい順
    Ly = 2.0 / 3.0
    cont = np.sort([np.pi**2 * (j**2 + (k / Ly) ** 2) for j in range(1, 8) for k in range(1, 8)])[:6]
    print(f"{'番号':>4} {'eigsh':>14} {'行列の固有値（公式）':>20} {'微分方程式の固有値':>18}")
    for i in range(6):
        print(f"{i + 1:4d} {lam[i]:14.8f} {disc[i]:20.8f} {cont[i]:18.8f}")
    print(f"eigsh と公式の差の最大値: {np.max(np.abs(lam - disc)):.2e}")
    # 大きいほうの固有値はシフトなしで求まる
    lam_max = spla.eigsh(A, k=1, which="LA", return_eigenvectors=False)
    lam_all = discrete_eigenvalues(nx, ny, h, nx * ny)
    print(f"最大固有値: eigsh {lam_max[0]:.8f}、公式 {lam_all[-1]:.8f}")
    print(f"条件数 κ(A) = {lam_all[-1] / lam_all[0]:.1f}")


if __name__ == "__main__":
    main()
