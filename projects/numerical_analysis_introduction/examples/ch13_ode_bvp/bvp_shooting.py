"""シューティング法で非線形の境界値問題 u'' = 1.5 u^2, u(0) = 4, u(1) = 1 を解く."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

Vector = npt.NDArray[np.float64]

U0, U1 = 4.0, 1.0  # 境界条件 u(0) = 4, u(1) = 1


def rhs(x: float, y: Vector) -> Vector:
    """u'' = 1.5 u^2 を 1 階化した右辺（y = [u, u']）."""
    return np.array([y[1], 1.5 * y[0] ** 2])


def shoot(s: float, x_eval: Vector | None = None) -> tuple[Vector, Vector]:
    """初期勾配 u'(0) = s として初期値問題を x = 1 まで解く.

    Args:
        s: 未知の初期勾配の試行値。
        x_eval: 解を出力する点（None なら solve_ivp が選んだ点）。

    Returns:
        点の配列 x と、各点での [u, u'] の配列（形状 (2, len(x))）。
    """
    sol = solve_ivp(rhs, (0.0, 1.0), [U0, s], t_eval=x_eval, rtol=1e-10, atol=1e-12)
    return sol.t, sol.y


def residual(s: float) -> float:
    """シューティング関数 F(s) = u(1; s) - 1（右端の境界条件のずれ）."""
    _, Y = shoot(s)
    return float(Y[0, -1] - U1)


def secant(F: Callable[[float], float], s0: float, s1: float, tol: float = 1e-10,
           max_iter: int = 50) -> tuple[float, list[float]]:
    """割線法で F(s) = 0 を解く.

    Args:
        F: 根を求める関数。
        s0: 1 つ目の初期値。
        s1: 2 つ目の初期値。
        tol: |s_{k+1} - s_k| に対する許容誤差。
        max_iter: 最大の反復回数。

    Returns:
        根の近似値と、反復ごとの s の履歴。
    """
    f0, f1 = F(s0), F(s1)
    history = [s0, s1]
    for _ in range(max_iter):
        s2 = s1 - f1 * (s1 - s0) / (f1 - f0)
        history.append(s2)
        if abs(s2 - s1) < tol * (1.0 + abs(s2)):
            return s2, history
        s0, f0, s1, f1 = s1, f1, s2, F(s2)
    raise RuntimeError("割線法が収束しなかった。")


def main() -> None:
    """2 つの解をシューティング法で求め、厳密解と比べる."""
    print("u'' = 1.5 u^2, u(0) = 4, u(1) = 1")
    print("\nシューティング関数 F(s) = u(1; s) - 1 の値")
    for s in [-50.0, -40.0, -30.0, -20.0, -10.0, -5.0, 0.0]:
        print(f"  s = {s:6.1f}: F(s) = {residual(s):10.4f}")
    print("\n割線法（初期値 s0 = -1, s1 = -2）の反復")
    s_a, hist = secant(residual, -1.0, -2.0)
    for k, s in enumerate(hist):
        print(f"  k = {k:2d}: s = {s:.12f}")
    s_b = float(brentq(residual, -40.0, -30.0, xtol=1e-12))
    print(f"\nbrentq（区間 [-40, -30]）で求めたもう 1 つの解: s = {s_b:.10f}")
    x = np.linspace(0.0, 1.0, 11)
    _, Y = shoot(s_a, x)
    exact = 4.0 / (1.0 + x) ** 2
    print(f"\n解 1（s = {s_a:.10f}）と厳密解 u = 4/(1+x)^2 の差の最大値: {np.max(np.abs(Y[0] - exact)):.3e}")
    _, Y = shoot(s_b, x)
    print(f"解 2（s = {s_b:.10f}）の最小値: u = {Y[0].min():.6f}（x = {x[np.argmin(Y[0])]:.1f} 付近）")


if __name__ == "__main__":
    main()
