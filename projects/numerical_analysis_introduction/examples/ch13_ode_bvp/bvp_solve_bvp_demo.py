"""scipy.integrate.solve_bvp でブラトゥ問題と、未知のパラメータ（固有値）を含む境界値問題を解く."""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_bvp

from bvp_bratu import bratu_exact, bratu_theta
from bvp_finite_difference import Vector

LAM = 1.0  # ブラトゥ問題のパラメータ λ


def bratu_rhs(x: Vector, y: Vector) -> Vector:
    """ブラトゥ問題を 1 階化した右辺（y = [u, u']、各列が 1 つの点）."""
    return np.vstack([y[1], -LAM * np.exp(y[0])])


def bratu_bc(ya: Vector, yb: Vector) -> Vector:
    """境界条件の残差 u(0) = 0, u(1) = 0."""
    return np.array([ya[0], yb[0]])


def string_rhs(x: Vector, y: Vector, p: Vector) -> Vector:
    """-u'' = λu を 1 階化した右辺。未知のパラメータ p[0] が固有値 λ."""
    return np.vstack([y[1], -p[0] * y[0]])


def string_bc(ya: Vector, yb: Vector, p: Vector) -> Vector:
    """境界条件 u(0) = 0, u(1) = 0 と、解の大きさを決める正規化 u'(0) = 1."""
    return np.array([ya[0], yb[0], ya[1] - 1.0])


def main() -> None:
    """初期推定を変えて 2 つの解を求め、固有値問題も解く."""
    x = np.linspace(0.0, 1.0, 11)
    xx = np.linspace(0.0, 1.0, 201)
    print(f"ブラトゥ問題 u'' + {LAM} e^u = 0, u(0) = u(1) = 0 を solve_bvp で解く（tol = 1e-6）")
    for name, amp, upper in [("初期推定 u = 0.1 sin(πx)", 0.1, False), ("初期推定 u = 4 sin(πx)", 4.0, True)]:
        y_guess = np.vstack([amp * np.sin(np.pi * x), amp * np.pi * np.cos(np.pi * x)])
        sol = solve_bvp(bratu_rhs, bratu_bc, x, y_guess, tol=1e-6)
        err = np.max(np.abs(sol.sol(xx)[0] - bratu_exact(xx, bratu_theta(LAM, upper))))
        print(f"  {name}: 成功 = {sol.success}, 反復 = {sol.niter}, 最終の格子点数 = {len(sol.x)}, "
              f"u(0.5) = {sol.sol(0.5)[0]:.8f}, 厳密解との差の最大値 = {err:.2e}")
    print("\n固有値問題 -u'' = λu, u(0) = u(1) = 0, u'(0) = 1（λ を未知のパラメータとして解く）")
    for lam0, k in [(8.0, 1), (30.0, 2), (100.0, 3)]:
        # 初期推定は k 番目のモードの形にする（形が違うと別の固有値に収束しうる）
        y_guess = np.vstack([np.sin(k * np.pi * x) / (k * np.pi), np.cos(k * np.pi * x)])
        sol = solve_bvp(string_rhs, string_bc, x, y_guess, p=[lam0], tol=1e-8)
        assert sol.p is not None
        lam = float(sol.p[0])
        print(f"  初期推定 λ = {lam0:5.1f}, sin({k}πx): λ = {lam:.10f}, (kπ)^2 = {(k * np.pi) ** 2:.10f}, "
              f"差 = {abs(lam - (k * np.pi) ** 2):.2e}")


if __name__ == "__main__":
    main()
