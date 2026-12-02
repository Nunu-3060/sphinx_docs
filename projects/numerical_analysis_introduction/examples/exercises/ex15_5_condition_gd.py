"""問 15.5 の解答: 2 次関数の条件数と、勾配降下法・BFGS 法の反復回数の関係を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def gd_exact(A: FloatArray, x0: FloatArray, tol: float, max_iter: int = 1_000_000) -> int:
    """f(x) = x^T A x / 2 を、厳密な直線探索付きの勾配降下法で最小化した反復回数を返す.

    2 次関数では、方向 -g に沿った最適な歩幅は α = (g・g) / (g・A g) と式で求まる。
    """
    x = x0.copy()
    for k in range(max_iter):
        g = A @ x
        if np.linalg.norm(g) <= tol:
            return k
        alpha = float(g @ g) / float(g @ (A @ g))
        x = x - alpha * g
    return max_iter


def bfgs_exact(A: FloatArray, x0: FloatArray, tol: float, max_iter: int = 1000) -> int:
    """同じ 2 次関数を、厳密な直線探索付きの BFGS 法で最小化した反復回数を返す."""
    n = x0.size
    x = x0.copy()
    B = np.eye(n)  # 逆ヘッセ行列の近似
    g = A @ x
    for k in range(max_iter):
        if np.linalg.norm(g) <= tol:
            return k
        p = -B @ g
        alpha = -float(g @ p) / float(p @ (A @ p))  # 方向 p に沿った最適な歩幅
        s = alpha * p
        x = x + s
        g_new = A @ x
        y = g_new - g
        rho = 1.0 / float(s @ y)
        V = np.eye(n) - rho * np.outer(s, y)
        B = V @ B @ V.T + rho * np.outer(s, s)
        g = g_new
    return max_iter


def main() -> None:
    """条件数 κ を変えて反復回数を比べる."""
    tol = 1e-8
    print("f(x, y) = (x^2 + κ y^2) / 2、初期値 (1, 1/κ)、‖∇f‖ <= 1e-8 で停止")
    print(f"{'κ':>8} {'勾配降下法':>10} {'理論の目安':>10} {'BFGS 法':>8}")
    for kappa in [1.0, 10.0, 100.0, 1000.0, 10000.0]:
        A = np.diag([1.0, kappa])
        x0 = np.array([1.0, 1.0 / kappa])  # 勾配降下法にとって最も不利な向きの初期値
        n_gd = gd_exact(A, x0, tol)
        # 誤差が 1 反復で (κ - 1)/(κ + 1) 倍になるとしたときの反復回数の目安
        factor = (kappa - 1.0) / (kappa + 1.0)
        g0 = float(np.linalg.norm(A @ x0))
        estimate = "-" if factor == 0.0 else f"{np.log(tol / g0) / np.log(factor):.0f}"
        print(f"{kappa:>8.0f} {n_gd:>10d} {estimate:>10} {bfgs_exact(A, x0, tol):>8d}")


if __name__ == "__main__":
    main()
