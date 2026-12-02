"""問 13.3 の解答: 線形の境界値問題を 2 回のシューティングと重ね合わせで解き、その限界を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

Vector = npt.NDArray[np.float64]


def linear_shooting(m: float, x: Vector) -> Vector:
    """u'' = m^2 u, u(0) = 1, u(1) = 0 を重ね合わせのシューティング法で解く.

    u(1; s) は s の 1 次関数なので、s = 0 と s = 1 の 2 回の試行から根が直接求まる。

    Args:
        m: 係数 m。
        x: 解を出力する点。

    Returns:
        各点での近似解 u。
    """

    def rhs(t: float, y: Vector) -> Vector:
        return np.array([y[1], m * m * y[0]])

    def shoot(s: float) -> Vector:
        sol = solve_ivp(rhs, (0.0, 1.0), [1.0, s], t_eval=x, method="DOP853", rtol=1e-12, atol=1e-14)
        result: Vector = sol.y[0]
        return result

    u0, u1 = shoot(0.0), shoot(1.0)
    # F(s) = u(1; s) = u0(1) + s (u1(1) - u0(1)) = 0 を解く
    s = -u0[-1] / (u1[-1] - u0[-1])
    result: Vector = u0 + s * (u1 - u0)
    return result


def finite_difference(m: float, n: int) -> Vector:
    """同じ問題を差分法で解く（比較用、密行列で解く簡単な実装）."""
    h = 1.0 / n
    A = (np.diag(np.full(n - 1, 2.0 / h**2 + m * m)) + np.diag(np.full(n - 2, -1.0 / h**2), 1)
         + np.diag(np.full(n - 2, -1.0 / h**2), -1))
    d = np.zeros(n - 1)
    d[0] = 1.0 / h**2
    u = np.zeros(n + 1)
    u[0] = 1.0
    u[1:-1] = np.linalg.solve(A, d)
    return u


def main() -> None:
    """m を大きくしたときのシューティング法と差分法の誤差を表示する."""
    n = 2000
    x = np.linspace(0.0, 1.0, n + 1)
    print("u'' = m^2 u, u(0) = 1, u(1) = 0（厳密解 sinh(m(1-x)) / sinh(m)）")
    print(f"{'m':>4} {'シューティング法の誤差':>20} {'差分法の誤差（n = 2000）':>24}")
    for m in [2.0, 10.0, 20.0, 30.0, 40.0]:
        exact = np.sinh(m * (1.0 - x)) / np.sinh(m)
        e_sh = np.max(np.abs(linear_shooting(m, x) - exact))
        e_fd = np.max(np.abs(finite_difference(m, n) - exact))
        print(f"{m:4.0f} {e_sh:20.3e} {e_fd:24.3e}")


if __name__ == "__main__":
    main()
