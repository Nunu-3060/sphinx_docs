"""線の方法: 熱方程式を空間だけ離散化し、常微分方程式系として solve_ivp で解く.

u_t = alpha u_xx（0 < x < 1、u(0, t) = u(1, t) = 0）の空間微分を中心差分で置き換えると、
内部の N - 1 個の節点の値 u(t) について du/dt = (alpha / dx^2) D u という常微分方程式系になる。
D = tridiag(1, -2, 1) の固有値は -4 sin^2(k pi / (2N)) なので、系は格子を細かくするほど硬くなる。
"""

from __future__ import annotations

from typing import Literal

import numpy as np
import numpy.typing as npt
import scipy.sparse as sp
from scipy.integrate import solve_ivp

Array = npt.NDArray[np.float64]


def tridiag(m: int, lower: float, diag: float, upper: float) -> sp.csr_matrix:
    """m x m の 3 重対角行列（下の副対角 lower、対角 diag、上の副対角 upper）を CSR 形式で返す."""
    i = np.arange(m)
    rows = np.concatenate([i[1:], i, i[:-1]])
    cols = np.concatenate([i[:-1], i, i[1:]])
    vals = np.concatenate([np.full(m - 1, lower), np.full(m, diag), np.full(m - 1, upper)])
    return sp.csr_matrix((vals, (rows, cols)), shape=(m, m))


def heat_operator(n: int, alpha: float) -> sp.csr_matrix:
    """内部の節点に対する (alpha / dx^2) tridiag(1, -2, 1) を返す（dx = 1 / n）."""
    m = n - 1
    dx = 1.0 / n
    k = alpha / dx**2
    return tridiag(m, k, -2.0 * k, k)


def solve_mol(n: int, alpha: float, t_end: float, method: Literal["RK45", "BDF"],
              use_sparsity: bool) -> tuple[Array, int, int, int]:
    """線の方法で熱方程式を解く.

    Args:
        n: 空間の分割数。
        alpha: 熱拡散率。
        t_end: 終了時刻。
        method: solve_ivp の手法（"RK45"、"BDF" など）。
        use_sparsity: True ならヤコビ行列の非零パターン（jac_sparsity）を渡す（BDF のときだけ使う）。

    Returns:
        t_end での解（内部の節点）、右辺の関数の呼び出し回数（差分によるヤコビ行列の近似で
        呼ばれた分を含む）、時間ステップ数、LU 分解の回数。
    """
    a = heat_operator(n, alpha)
    x = np.linspace(0.0, 1.0, n + 1)[1:-1]
    u0 = np.sin(np.pi * x)

    calls = [0]  # 右辺の関数が呼ばれた回数

    def rhs(t: float, u: Array) -> Array:
        calls[0] += 1
        return np.asarray(a @ u, dtype=np.float64)

    if use_sparsity:
        pattern = a.copy()
        pattern.data[:] = 1.0  # 3 重対角の非零パターン（値は使われない）
        sol = solve_ivp(rhs, (0.0, t_end), u0, method=method, rtol=1e-6, atol=1e-9, jac_sparsity=pattern)
    else:
        sol = solve_ivp(rhs, (0.0, t_end), u0, method=method, rtol=1e-6, atol=1e-9)
    return np.asarray(sol.y[:, -1], dtype=np.float64), calls[0], len(sol.t) - 1, int(sol.nlu)


def main() -> None:
    """陽的な RK45 と陰的な BDF の評価回数と誤差を比べる."""
    alpha, t_end = 1.0, 0.2
    print("熱方程式 u_t = u_xx、u0 = sin(pi x)、t = 0.2 まで（rtol = 1e-6、atol = 1e-9）")
    print("（calls: 右辺の関数の呼び出し回数、steps: 時間ステップ数、nlu: LU 分解の回数）")
    print(f"{'N':>5s} {'method':<12s} {'calls':>8s} {'steps':>6s} {'nlu':>6s} {'max error':>11s}")
    for n in (25, 50, 100):
        x = np.linspace(0.0, 1.0, n + 1)[1:-1]
        # 半離散系の厳密解（空間の打ち切り誤差を含む）: 最低次のモードの固有値で減衰する
        lam = -4.0 * alpha * n**2 * np.sin(np.pi / (2 * n)) ** 2
        exact = np.exp(lam * t_end) * np.sin(np.pi * x)
        cases: list[tuple[Literal["RK45", "BDF"], bool, str]] = [
            ("RK45", False, "RK45"), ("BDF", False, "BDF"), ("BDF", True, "BDF+sparse")]
        for method, sparsity, label in cases:
            u, calls, steps, nlu = solve_mol(n, alpha, t_end, method, sparsity)
            err = float(np.max(np.abs(u - exact)))
            print(f"{n:5d} {label:<12s} {calls:8d} {steps:6d} {nlu:6d} {err:11.3e}")


if __name__ == "__main__":
    main()
