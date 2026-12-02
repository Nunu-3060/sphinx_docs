"""2 次元ポアソン方程式の 5 点差分の係数行列を疎行列（CSR 形式）で作る.

単位正方形 (0, 1) x (0, 1) の内部に n x n 個の格子点をとり、境界で u = 0 とした
-Δu = f の 5 点差分の連立一次方程式 A u = b を作る。格子点は x 方向を先に番号付けする。
微分方程式と差分法そのものは 14 章で扱う。
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp

FloatArray = npt.NDArray[np.float64]


def poisson_matrix_2d(n: int) -> sp.csr_array:
    """5 点差分のラプラシアン（の符号を反転したもの）の係数行列を作る.

    Args:
        n: 1 方向の内部の格子点の数。未知数の数は n * n になる。

    Returns:
        (n*n) x (n*n) の対称正定値な疎行列（CSR 形式）。刻み幅 h = 1 / (n + 1) の 1 / h**2 倍を含む。
    """
    h = 1.0 / (n + 1)
    # 1 次元の 2 階差分の行列 T = tridiag(-1, 2, -1)
    T = sp.diags_array([[-1.0] * (n - 1), [2.0] * n, [-1.0] * (n - 1)], offsets=[-1, 0, 1])
    In = sp.eye_array(n)
    # クロネッカー積で 2 次元に拡張する: A = (I ⊗ T + T ⊗ I) / h^2
    A = (sp.kron(In, T) + sp.kron(T, In)) / h**2
    return sp.csr_array(A)


def poisson_rhs_2d(n: int) -> tuple[FloatArray, FloatArray]:
    """厳密解 u = g(x) g(y), g(t) = t (1 - t) e^t に対応する右辺 b と、格子点での厳密解を返す.

    g''(t) = -t (t + 3) e^t なので f = -Δu = -(g''(x) g(y) + g(x) g''(y)) である。

    Args:
        n: 1 方向の内部の格子点の数。

    Returns:
        右辺 b（格子点での f の値）と厳密解 u の組。どちらも長さ n * n。
    """
    h = 1.0 / (n + 1)
    t = h * np.arange(1, n + 1)
    g = t * (1.0 - t) * np.exp(t)
    g2 = -t * (t + 3.0) * np.exp(t)
    # 行が y 方向、列が x 方向。ravel で x 方向の番号が先に進む
    u = np.outer(g, g)
    f = -(np.outer(g, g2) + np.outer(g2, g))
    return f.ravel(), u.ravel()


def poisson_condition_number(n: int) -> float:
    """5 点差分の行列の 2 ノルムの条件数を固有値の公式から求める.

    固有値は λ_{jk} = (4 / h^2) (sin^2(jπh/2) + sin^2(kπh/2)), j, k = 1, ..., n である。

    Args:
        n: 1 方向の内部の格子点の数。

    Returns:
        最大固有値と最小固有値の比 κ_2(A)。
    """
    h = 1.0 / (n + 1)
    lam_min = 8.0 / h**2 * np.sin(np.pi * h / 2) ** 2
    lam_max = 8.0 / h**2 * np.sin(n * np.pi * h / 2) ** 2
    return float(lam_max / lam_min)


def main() -> None:
    """行列の大きさ・非零要素の数・記憶容量・条件数を表示する."""
    A4 = poisson_matrix_2d(3)
    print("n = 3 のときの行列 A * h^2（9 x 9）:")
    h = 1.0 / 4
    print((A4.toarray() * h**2).astype(int))
    print()
    print(f"{'n':>5} {'未知数 N':>9} {'非零要素':>9} {'CSR [MB]':>10} {'密行列 [GB]':>12} {'条件数 κ':>12}")
    for n in (10, 30, 100, 300, 1000):
        A = poisson_matrix_2d(n)
        N = n * n
        csr_bytes = A.data.nbytes + A.indices.nbytes + A.indptr.nbytes
        dense_bytes = 8 * N * N
        print(f"{n:5d} {N:9d} {A.nnz:9d} {csr_bytes / 1e6:10.3f} {dense_bytes / 1e9:12.3f} "
              f"{poisson_condition_number(n):12.4e}")
    # 固有値の公式を密行列の固有値計算で確かめる
    n = 10
    lam = np.linalg.eigvalsh(poisson_matrix_2d(n).toarray())
    print()
    print(f"n = {n}: 固有値から求めた条件数 {lam[-1] / lam[0]:.6e}、公式 {poisson_condition_number(n):.6e}")


if __name__ == "__main__":
    main()
