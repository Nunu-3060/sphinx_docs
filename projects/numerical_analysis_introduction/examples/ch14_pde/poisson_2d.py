"""2 次元のポアソン方程式を 5 点差分と疎行列の直接法で解く.

解く問題は -(u_xx + u_yy) = f（単位正方形の内部）、境界で u = 0 である。
格子は x_i = i h、y_j = j h（h = 1 / N）とし、内部の (N - 1)^2 個の点の値を未知数とする。
未知数は x の添字が速く変わる順（k = (j - 1)(N - 1) + (i - 1)）に並べる。
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve

Array = npt.NDArray[np.float64]
Func2D = Callable[[Array, Array], Array]


def tridiag(m: int, lower: float, diag: float, upper: float) -> sp.csr_matrix:
    """m x m の 3 重対角行列（下の副対角 lower、対角 diag、上の副対角 upper）を CSR 形式で返す."""
    i = np.arange(m)
    rows = np.concatenate([i[1:], i, i[:-1]])
    cols = np.concatenate([i[:-1], i, i[1:]])
    vals = np.concatenate([np.full(m - 1, lower), np.full(m, diag), np.full(m - 1, upper)])
    return sp.csr_matrix((vals, (rows, cols)), shape=(m, m))


def laplacian_1d(m: int, h: float) -> sp.csr_matrix:
    """1 次元の -d^2/dx^2 の差分行列 tridiag(-1, 2, -1) / h^2（m x m）を返す."""
    return tridiag(m, -1.0 / h**2, 2.0 / h**2, -1.0 / h**2)


def laplacian_2d(n: int) -> sp.csr_matrix:
    """単位正方形を n 等分した格子の 5 点差分行列 A（-Δ の近似）を返す.

    A = I ⊗ T + T ⊗ I（T は 1 次元の差分行列）で、大きさは (n - 1)^2 x (n - 1)^2。

    Args:
        n: 各方向の分割数。

    Returns:
        CSR 形式の疎行列。
    """
    m = n - 1
    h = 1.0 / n
    t = laplacian_1d(m, h)
    eye = sp.identity(m, format="csr")
    return sp.csr_matrix(sp.kron(eye, t) + sp.kron(t, eye))


def solve_poisson(f: Func2D, n: int) -> tuple[Array, Array, Array]:
    """境界で 0 の 2 次元ポアソン方程式を解く.

    Args:
        f: 右辺 f(x, y)（配列を受け取って配列を返す）。
        n: 各方向の分割数。

    Returns:
        内部の格子点の座標 X, Y と数値解 U（いずれも (n - 1) x (n - 1)、行が y、列が x）。
    """
    h = 1.0 / n
    x = np.linspace(h, 1.0 - h, n - 1)
    xx, yy = np.meshgrid(x, x)  # 行が y、列が x なので ravel() で x が速く変わる
    a = laplacian_2d(n)
    u = spsolve(a.tocsc(), f(xx, yy).ravel())
    return xx, yy, np.asarray(u, dtype=np.float64).reshape(n - 1, n - 1)


def u_exact(x: Array, y: Array) -> Array:
    """検証に使う製造解 u = exp(x) sin(pi x) y (1 - y)（境界で 0）."""
    return np.exp(x) * np.sin(np.pi * x) * y * (1.0 - y)


def f_exact(x: Array, y: Array) -> Array:
    """製造解に対応する右辺 f = -(u_xx + u_yy) を返す.

    g(x) = exp(x) sin(pi x)、q(y) = y (1 - y) とすると u = g q で、
    g'' = exp(x) ((1 - pi^2) sin(pi x) + 2 pi cos(pi x))、q'' = -2 である。
    """
    g = np.exp(x) * np.sin(np.pi * x)
    g2 = np.exp(x) * ((1.0 - np.pi**2) * np.sin(np.pi * x) + 2.0 * np.pi * np.cos(np.pi * x))
    q = y * (1.0 - y)
    return -(g2 * q - 2.0 * g)


def main() -> None:
    """格子を細かくしたときの誤差と収束次数、行列の大きさを表示する."""
    print("製造解 u = exp(x) sin(pi x) y (1 - y) に対する誤差")
    print("（unknowns: 未知数の数、nnz: 行列の非零要素の数）")
    print(f"{'N':>5s} {'unknowns':>9s} {'nnz':>9s} {'max error':>11s} {'order':>6s}")
    prev = 0.0
    for n in (8, 16, 32, 64, 128, 256):
        xx, yy, u = solve_poisson(f_exact, n)
        err = float(np.max(np.abs(u - u_exact(xx, yy))))
        nnz = laplacian_2d(n).nnz
        order = f"{np.log2(prev / err):6.2f}" if prev > 0 else ""
        print(f"{n:5d} {(n - 1) ** 2:9d} {nnz:9d} {err:11.3e} {order:>6s}")
        prev = err


if __name__ == "__main__":
    main()
