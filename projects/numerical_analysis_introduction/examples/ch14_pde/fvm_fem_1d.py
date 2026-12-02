"""1 次元のポアソン方程式を差分法・有限体積法・有限要素法で解いて比べる.

解く問題は -u'' = f（0 < x < 1）、u(0) = u(1) = 0 である。
節点は x_i = i h（i = 0, 1, ..., N、h = 1 / N）とし、内部の N - 1 個の節点の値を未知数とする。
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
from scipy.sparse.linalg import spsolve

Array = npt.NDArray[np.float64]
Func = Callable[[Array], Array]

# 区間 [-1, 1] の 3 点ガウス・ルジャンドル公式の節点と重み（荷重の積分に使う）
GAUSS_X, GAUSS_W = np.polynomial.legendre.leggauss(3)


def integrate(g: Func, a: float, b: float) -> float:
    """区間 [a, b] での g の積分を 3 点ガウス・ルジャンドル公式で求める."""
    mid, half = 0.5 * (a + b), 0.5 * (b - a)
    return float(half * np.sum(GAUSS_W * g(mid + half * GAUSS_X)))


def tridiag(m: int, lower: float, diag: float, upper: float) -> sp.csr_matrix:
    """m x m の 3 重対角行列（下の副対角 lower、対角 diag、上の副対角 upper）を CSR 形式で返す."""
    i = np.arange(m)
    rows = np.concatenate([i[1:], i, i[:-1]])
    cols = np.concatenate([i[:-1], i, i[1:]])
    vals = np.concatenate([np.full(m - 1, lower), np.full(m, diag), np.full(m - 1, upper)])
    return sp.csr_matrix((vals, (rows, cols)), shape=(m, m))


def fdm_system(f: Func, n: int) -> tuple[sp.csr_matrix, Array]:
    """差分法: 節点で -(u_{i-1} - 2 u_i + u_{i+1}) / h^2 = f(x_i) とする."""
    h = 1.0 / n
    m = n - 1
    a = tridiag(m, -1.0 / h**2, 2.0 / h**2, -1.0 / h**2)
    x = np.linspace(h, 1.0 - h, m)
    return a, f(x)


def fvm_system(f: Func, n: int) -> tuple[sp.csr_matrix, Array]:
    """有限体積法: 節点 x_i を囲む検査体積 [x_i - h/2, x_i + h/2] で保存則を立てる.

    検査体積で -u'' = f を積分すると、境界の流束 q = -u' の差が湧き出しに等しい:
    q(x_{i+1/2}) - q(x_{i-1/2}) = ∫ f dx。流束は q_{i+1/2} ≈ -(u_{i+1} - u_i) / h と近似する。
    面ごとに流束を計算し、両側の検査体積に符号を変えて足し込む（保存形）。
    """
    h = 1.0 / n
    m = n - 1
    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    for k in range(n):
        # 節点 k と k + 1 の間の面の流束 q = (u_k - u_{k+1}) / h の係数（節点番号 → 係数）
        flux = {k: 1.0 / h, k + 1: -1.0 / h}
        # 流束は節点 k の検査体積から出て（+）、節点 k + 1 の検査体積に入る（-）
        for node, sign in ((k, 1.0), (k + 1, -1.0)):
            if not 1 <= node <= n - 1:
                continue  # 境界の節点（値は既知の 0）には式を立てない
            for col, coef in flux.items():
                if 1 <= col <= n - 1:
                    rows.append(node - 1)  # 未知数の番号は節点番号 - 1
                    cols.append(col - 1)
                    vals.append(sign * coef)
    a = sp.csr_matrix((vals, (rows, cols)), shape=(m, m))
    b = np.array([integrate(f, (i - 0.5) * h, (i + 0.5) * h) for i in range(1, n)])
    return a, b


def fem_system(f: Func, n: int) -> tuple[sp.csr_matrix, Array]:
    """有限要素法: 区分線形の帽子関数で弱形式 ∫ u' v' dx = ∫ f v dx を離散化する.

    要素 [x_e, x_{e+1}] ごとに要素剛性行列 (1/h) [[1, -1], [-1, 1]] と
    要素荷重ベクトル ∫ f phi dx を計算し、全体に足し込む（組み立て）。
    """
    h = 1.0 / n
    m = n - 1
    rows: list[int] = []
    cols: list[int] = []
    vals: list[float] = []
    b = np.zeros(m)
    k_elem = np.array([[1.0, -1.0], [-1.0, 1.0]]) / h
    for e in range(n):
        xl, xr = e * h, (e + 1) * h
        nodes = (e - 1, e)  # 要素の左右の節点の未知数の番号（境界なら範囲外）
        # 要素内の 2 つの形状関数（左の節点で 1 → 右で 0、その逆）

        def phi_left(x: Array, xr: float = xr) -> Array:
            return (xr - x) / h

        def phi_right(x: Array, xl: float = xl) -> Array:
            return (x - xl) / h

        loads = (integrate(lambda x: f(x) * phi_left(x), xl, xr), integrate(lambda x: f(x) * phi_right(x), xl, xr))
        for a_loc, p in enumerate(nodes):
            if not 0 <= p < m:
                continue
            b[p] += loads[a_loc]
            for b_loc, q in enumerate(nodes):
                if 0 <= q < m:
                    rows.append(p)
                    cols.append(q)
                    vals.append(float(k_elem[a_loc, b_loc]))
    return sp.csr_matrix((vals, (rows, cols)), shape=(m, m)), b


def u_exact(x: Array) -> Array:
    """厳密解 u = x (1 - x) exp(x)."""
    return x * (1.0 - x) * np.exp(x)


def f_rhs(x: Array) -> Array:
    """右辺 f = -u'' = x (3 + x) exp(x)."""
    return x * (3.0 + x) * np.exp(x)


def main() -> None:
    """3 つの方法の行列と、節点での誤差を比べる."""
    n = 4
    h = 1.0 / n
    print(f"N = {n}（h = {h}）の行列")
    for name, system, scale in (("差分法 × h^2", fdm_system, h**2), ("有限体積法 × h", fvm_system, h),
                                ("有限要素法 × h", fem_system, h)):
        a, _ = system(f_rhs, n)
        print(name)
        print(a.toarray() * scale)

    print()
    print("節点での最大誤差（FDM: 差分法、FVM: 有限体積法、FEM: 有限要素法）")
    print(f"{'N':>5s} {'FDM':>11s} {'FVM':>11s} {'FEM':>11s}")
    for n in (8, 16, 32, 64, 128):
        x = np.linspace(0.0, 1.0, n + 1)[1:-1]
        errs = []
        for system in (fdm_system, fvm_system, fem_system):
            a, b = system(f_rhs, n)
            u = np.asarray(spsolve(a.tocsc(), b), dtype=np.float64)
            errs.append(float(np.max(np.abs(u - u_exact(x)))))
        print(f"{n:5d} {errs[0]:11.3e} {errs[1]:11.3e} {errs[2]:11.3e}")


if __name__ == "__main__":
    main()
