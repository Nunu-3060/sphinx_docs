"""シンプレクティック積分法（シンプレクティック・オイラー法・Verlet 法）と RK4 の長時間のエネルギー誤差を比べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

from ode_runge_kutta import RK4, Vector, rk_solve

Force = Callable[[npt.NDArray[np.float64]], npt.NDArray[np.float64]]


def harmonic_force(q: Vector) -> Vector:
    """調和振動子の力 F(q) = -q（ポテンシャル V(q) = q^2 / 2）."""
    return -q


def harmonic_energy(q: Vector, p: Vector) -> Vector:
    """調和振動子のエネルギー H = p^2 / 2 + q^2 / 2."""
    result: Vector = 0.5 * p * p + 0.5 * q * q
    return result


def explicit_euler_qp(force: Force, q0: float, p0: float, h: float, n: int) -> tuple[Vector, Vector]:
    """前進オイラー法で q' = p, p' = F(q) を解く（比較用）.

    Args:
        force: 力 F(q) を返す関数。
        q0: 位置の初期値。
        p0: 運動量の初期値。
        h: 刻み幅。
        n: ステップ数。

    Returns:
        位置の配列 q と運動量の配列 p（長さ n + 1）。
    """
    q, p = np.empty(n + 1), np.empty(n + 1)
    q[0], p[0] = q0, p0
    for k in range(n):
        q[k + 1] = q[k] + h * p[k]
        p[k + 1] = p[k] + h * force(q[k:k + 1])[0]
    return q, p


def symplectic_euler(force: Force, q0: float, p0: float, h: float, n: int) -> tuple[Vector, Vector]:
    """シンプレクティック・オイラー法: 運動量を先に更新し、新しい運動量で位置を更新する.

    p_{k+1} = p_k + h F(q_k)、q_{k+1} = q_k + h p_{k+1}。

    Args:
        force: 力 F(q) を返す関数。
        q0: 位置の初期値。
        p0: 運動量の初期値。
        h: 刻み幅。
        n: ステップ数。

    Returns:
        位置の配列 q と運動量の配列 p（長さ n + 1）。
    """
    q, p = np.empty(n + 1), np.empty(n + 1)
    q[0], p[0] = q0, p0
    for k in range(n):
        p[k + 1] = p[k] + h * force(q[k:k + 1])[0]
        q[k + 1] = q[k] + h * p[k + 1]
    return q, p


def velocity_verlet(force: Force, q0: float, p0: float, h: float, n: int) -> tuple[Vector, Vector]:
    """速度 Verlet 法（2 次のシンプレクティック積分法）で解く.

    p_{k+1/2} = p_k + (h/2) F(q_k)、q_{k+1} = q_k + h p_{k+1/2}、p_{k+1} = p_{k+1/2} + (h/2) F(q_{k+1})。

    Args:
        force: 力 F(q) を返す関数。
        q0: 位置の初期値。
        p0: 運動量の初期値。
        h: 刻み幅。
        n: ステップ数。

    Returns:
        位置の配列 q と運動量の配列 p（長さ n + 1）。
    """
    q, p = np.empty(n + 1), np.empty(n + 1)
    q[0], p[0] = q0, p0
    a = force(q[0:1])[0]
    for k in range(n):
        p_half = p[k] + 0.5 * h * a
        q[k + 1] = q[k] + h * p_half
        a = force(q[k + 1:k + 2])[0]  # 新しい位置での力は次のステップでも使える（1 ステップで評価 1 回）
        p[k + 1] = p_half + 0.5 * h * a
    return q, p


def rk4_qp(force: Force, q0: float, p0: float, h: float, n: int) -> tuple[Vector, Vector]:
    """古典的 RK4 で q' = p, p' = F(q) を解く（比較用）.

    Args:
        force: 力 F(q) を返す関数。
        q0: 位置の初期値。
        p0: 運動量の初期値。
        h: 刻み幅。
        n: ステップ数。

    Returns:
        位置の配列 q と運動量の配列 p（長さ n + 1）。
    """

    def f(t: float, y: Vector) -> Vector:
        return np.array([y[1], force(y[0:1])[0]])

    _, Y = rk_solve(f, 0.0, n * h, np.array([q0, p0]), n, RK4)
    return Y[:, 0], Y[:, 1]


def main() -> None:
    """調和振動子を長時間解き、エネルギーの相対誤差の最大値と位置の誤差を表示する."""
    h = 0.25
    print(f"調和振動子 q' = p, p' = -q, q(0) = 1, p(0) = 0、刻み幅 h = {h}")
    print("エネルギーの相対誤差 max|H - H0| / H0（区間 [0, T] での最大値）と終端の位置の誤差 |q(T) - cos T|")
    methods = {
        "前進オイラー法": explicit_euler_qp,
        "シンプレクティック・オイラー法": symplectic_euler,
        "速度 Verlet 法": velocity_verlet,
        "RK4": rk4_qp,
    }
    for name, method in methods.items():
        print(f"\n{name}")
        print(f"{'T':>8} {'エネルギー誤差':>14} {'位置の誤差':>12}")
        for T in [10.0, 100.0, 1000.0, 10000.0]:
            if name == "前進オイラー法" and T > 100.0:
                continue  # 誤差が指数関数的に増えて意味のある値にならない
            n = int(round(T / h))
            q, p = method(harmonic_force, 1.0, 0.0, h, n)
            dH = float(np.max(np.abs(harmonic_energy(q, p) - 0.5)) / 0.5)
            print(f"{T:8.0f} {dH:14.4e} {abs(q[-1] - np.cos(T)):12.4e}")


if __name__ == "__main__":
    main()
