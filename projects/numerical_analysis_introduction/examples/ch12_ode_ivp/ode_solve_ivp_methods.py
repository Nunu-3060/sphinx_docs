"""scipy.integrate.solve_ivp の手法・許容誤差・密出力を試す."""

from __future__ import annotations

from typing import Literal

import numpy as np
from scipy.integrate import solve_ivp

from ode_runge_kutta import Vector, exact_oscillator, f_oscillator

Method = Literal["RK23", "RK45", "DOP853", "Radau", "BDF", "LSODA"]
METHODS: list[Method] = ["RK23", "RK45", "DOP853", "Radau", "BDF", "LSODA"]


def compare_methods(rtol: float, atol: float) -> list[tuple[str, int, int, float]]:
    """減衰振動を各手法で解き、ステップ数・関数評価回数・終端の誤差を返す.

    Args:
        rtol: 相対許容誤差。
        atol: 絶対許容誤差。

    Returns:
        (手法名, ステップ数, f の評価回数, 誤差) のリスト。
    """
    results: list[tuple[str, int, int, float]] = []
    exact = exact_oscillator(10.0)
    for method in METHODS:
        sol = solve_ivp(f_oscillator, (0.0, 10.0), [1.0, 0.0], method=method, rtol=rtol, atol=atol)
        err = float(np.linalg.norm(sol.y[:, -1] - exact))
        results.append((method, len(sol.t) - 1, sol.nfev, err))
    return results


def dense_output_error(t_eval: Vector) -> float:
    """dense_output=True で得た連続な近似解の、与えた時刻での誤差の最大値を返す."""
    sol = solve_ivp(f_oscillator, (0.0, 10.0), [1.0, 0.0], method="RK45", rtol=1e-8, atol=1e-10, dense_output=True)
    assert sol.sol is not None
    Y = sol.sol(t_eval)  # 形状 (次元, len(t_eval))
    exact = np.array([exact_oscillator(t) for t in t_eval]).T
    return float(np.max(np.abs(Y - exact)))


def main() -> None:
    """手法と許容誤差を変えた結果と、密出力の誤差を表示する."""
    print("減衰振動 x'' + 0.2x' + x = 0 を t = 10 まで解く")
    for rtol, atol in [(1e-3, 1e-6), (1e-6, 1e-9), (1e-9, 1e-12)]:
        print(f"\nrtol = {rtol:.0e}, atol = {atol:.0e}")
        print(f"{'手法':<8} {'ステップ数':>10} {'f の評価':>8} {'終端の誤差':>12}")
        for method, steps, nfev, err in compare_methods(rtol, atol):
            print(f"{method:<8} {steps:10d} {nfev:8d} {err:12.3e}")
    t_eval = np.linspace(0.0, 10.0, 1001)
    print(f"\n密出力（RK45, rtol = 1e-8）の 1001 点での最大誤差: {dense_output_error(t_eval):.3e}")


if __name__ == "__main__":
    main()
