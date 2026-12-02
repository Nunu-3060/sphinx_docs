"""硬い問題を陽解法と陰解法（後退オイラー法・BDF2）で解き比べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

from ode_euler import euler

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]
RHS = Callable[[float, Vector], Vector]
Jacobian = Callable[[float, Vector], Matrix]

STIFF_LAMBDA = -1000.0  # 速く減衰する成分の固有値


def f_stiff(t: float, y: Vector) -> Vector:
    """硬い試験問題 y' = λ(y - cos t) - sin t の右辺（λ = -1000）."""
    result: Vector = STIFF_LAMBDA * (y - np.cos(t)) - np.sin(t)
    return result


def jac_stiff(t: float, y: Vector) -> Matrix:
    """硬い試験問題のヤコビ行列 ∂f/∂y（1 × 1 行列）."""
    return np.array([[STIFF_LAMBDA]])


def exact_stiff(t: Vector, y0: float = 0.0) -> Vector:
    """硬い試験問題の厳密解 y(t) = cos t + (y0 - 1) exp(λt)."""
    result: Vector = np.cos(t) + (y0 - 1.0) * np.exp(STIFF_LAMBDA * t)
    return result


def newton_implicit(
    g_rhs: Vector, f: RHS, jac: Jacobian, t: float, y_guess: Vector, gamma: float, tol: float = 1e-12
) -> tuple[Vector, int]:
    """陰解法の各ステップの方程式 Y - gamma f(t, Y) = g_rhs をニュートン法で解く.

    Args:
        g_rhs: 方程式の右辺（既知の値から作るベクトル）。
        f: 右辺の関数 f(t, y)。
        jac: ヤコビ行列 ∂f/∂y を返す関数。
        t: 新しい時刻。
        y_guess: ニュートン法の初期値（前のステップの値など）。
        gamma: f にかかる係数（後退オイラー法では h、BDF2 では 2h/3）。
        tol: 修正量の大きさに対する許容誤差。

    Returns:
        方程式の解 Y と反復回数。
    """
    Y = y_guess.copy()
    eye = np.eye(len(Y))
    for it in range(1, 51):
        G = Y - gamma * f(t, Y) - g_rhs
        # ニュートン法の修正量: (I - gamma J) dY = -G
        dY = np.linalg.solve(eye - gamma * jac(t, Y), -G)
        Y = Y + dY
        if np.linalg.norm(dY) <= tol * (1.0 + np.linalg.norm(Y)):
            return Y, it
    raise RuntimeError("ニュートン法が収束しなかった。")


def backward_euler(f: RHS, jac: Jacobian, t0: float, t_end: float, y0: Vector, n: int) -> tuple[Vector, Vector]:
    """後退オイラー法 y_{n+1} = y_n + h f(t_{n+1}, y_{n+1}) で解く.

    Args:
        f: 右辺の関数 f(t, y)。
        jac: ヤコビ行列を返す関数。
        t0: 初期時刻。
        t_end: 終了時刻。
        y0: 初期値。
        n: ステップ数。

    Returns:
        時刻の配列 t と解の配列 Y。
    """
    h = (t_end - t0) / n
    t = np.linspace(t0, t_end, n + 1)
    Y = np.empty((n + 1, len(y0)))
    Y[0] = y0
    for j in range(n):
        Y[j + 1], _ = newton_implicit(Y[j], f, jac, t[j + 1], Y[j], h)
    return t, Y


def bdf2(f: RHS, jac: Jacobian, t0: float, t_end: float, y0: Vector, n: int) -> tuple[Vector, Vector]:
    """2 次の後退微分公式（BDF2）で解く.

    y_{n+1} - (4/3) y_n + (1/3) y_{n-1} = (2/3) h f(t_{n+1}, y_{n+1})。
    最初の 1 ステップは後退オイラー法で進める。

    Args:
        f: 右辺の関数 f(t, y)。
        jac: ヤコビ行列を返す関数。
        t0: 初期時刻。
        t_end: 終了時刻。
        y0: 初期値。
        n: ステップ数。

    Returns:
        時刻の配列 t と解の配列 Y。
    """
    h = (t_end - t0) / n
    t = np.linspace(t0, t_end, n + 1)
    Y = np.empty((n + 1, len(y0)))
    Y[0] = y0
    Y[1], _ = newton_implicit(Y[0], f, jac, t[1], Y[0], h)
    for j in range(1, n):
        rhs = (4.0 * Y[j] - Y[j - 1]) / 3.0
        Y[j + 1], _ = newton_implicit(rhs, f, jac, t[j + 1], Y[j], 2.0 * h / 3.0)
    return t, Y


def main() -> None:
    """前進オイラー法の破綻と、陰解法の誤差の次数を表示する."""
    y0 = np.array([0.0])
    print("硬い試験問題 y' = -1000(y - cos t) - sin t, y(0) = 0, 0 <= t <= 2")
    print("\n前進オイラー法（安定条件 h <= 2/1000 = 0.002）")
    print(f"{'h':>10} {'終端の誤差':>12}")
    for n in [900, 1000, 1100, 4000]:
        t, Y = euler(f_stiff, 0.0, 2.0, y0, n)
        err = abs(float(Y[-1, 0] - exact_stiff(t[-1:])[0]))
        print(f"{2.0 / n:10.3e} {err:12.4e}")
    print("\n陰解法（大きな刻み幅でも安定）")
    print(f"{'n':>6} {'h':>10} {'後退オイラー':>12} {'次数':>6} {'BDF2':>12} {'次数':>6}")
    prev_be = prev_bdf = 0.0
    for n in [10, 20, 40, 80, 160, 320]:
        t, Ybe = backward_euler(f_stiff, jac_stiff, 0.0, 2.0, y0, n)
        _, Ybdf = bdf2(f_stiff, jac_stiff, 0.0, 2.0, y0, n)
        exact = float(exact_stiff(t[-1:])[0])
        e_be, e_bdf = abs(float(Ybe[-1, 0]) - exact), abs(float(Ybdf[-1, 0]) - exact)
        p_be = f"{np.log2(prev_be / e_be):6.2f}" if prev_be else f"{'-':>6}"
        p_bdf = f"{np.log2(prev_bdf / e_bdf):6.2f}" if prev_bdf else f"{'-':>6}"
        print(f"{n:6d} {2.0 / n:10.3e} {e_be:12.4e} {p_be} {e_bdf:12.4e} {p_bdf}")
        prev_be, prev_bdf = e_be, e_bdf


if __name__ == "__main__":
    main()
