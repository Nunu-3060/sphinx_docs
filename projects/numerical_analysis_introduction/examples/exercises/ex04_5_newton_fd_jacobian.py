"""問 4.5 の解答: ヤコビ行列を差分で近似した多変数のニュートン法."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]


def F(v: Vector) -> Vector:
    """連立方程式 x^2 + y^2 = 4, e^x + y = 1."""
    x, y = v
    return np.array([x * x + y * y - 4.0, math.exp(x) + y - 1.0])


def J_exact(v: Vector) -> Matrix:
    """F のヤコビ行列（解析的に求めたもの）."""
    x, y = v
    return np.array([[2.0 * x, 2.0 * y], [math.exp(x), 1.0]])


def J_fd(v: Vector) -> Matrix:
    """F のヤコビ行列を前進差分で近似する（刻み幅は h_j = sqrt(ε) max(1, |v_j|)）."""
    n = len(v)
    f0 = F(v)
    J = np.zeros((n, n))
    for j in range(n):
        h = math.sqrt(2.0**-52) * max(1.0, abs(v[j]))
        e = np.zeros(n)
        e[j] = h
        J[:, j] = (F(v + e) - f0) / h
    return J


def newton_system(jac: Callable[[Vector], Matrix], x0: Vector, n_iter: int = 8) -> list[Vector]:
    """多変数のニュートン法を n_iter 回行い、近似値の列を返す（停止判定は ||F|| = 0 のみ）.

    Args:
        jac: ヤコビ行列（またはその近似）を返す関数。
        x0: 初期値。
        n_iter: 反復回数。

    Returns:
        初期値を含む近似値の列。
    """
    xs = [np.array(x0, dtype=np.float64)]
    for _ in range(n_iter):
        x = xs[-1]
        fx = F(x)
        if not np.any(fx):
            break
        xs.append(x + np.linalg.solve(jac(x), -fx))
    return xs


def main() -> None:
    """解析的なヤコビ行列と差分近似のヤコビ行列で、誤差の減り方を比べる."""
    x0 = np.array([1.0, -1.5])
    exact = newton_system(J_exact, x0, 30)[-1]  # 十分に反復した値を真の解とみなす
    print(f"解（参照値）: ({exact[0]:.15f}, {exact[1]:.15f})")
    print(" k   誤差（解析的な J）   誤差（差分の J）")
    xs_a = newton_system(J_exact, x0)
    xs_d = newton_system(J_fd, x0)
    for k in range(max(len(xs_a), len(xs_d))):
        ea = f"{np.linalg.norm(xs_a[k] - exact):.3e}" if k < len(xs_a) else ""
        ed = f"{np.linalg.norm(xs_d[k] - exact):.3e}" if k < len(xs_d) else ""
        print(f"{k:2d}  {ea:>12s}         {ed:>12s}")


if __name__ == "__main__":
    main()
