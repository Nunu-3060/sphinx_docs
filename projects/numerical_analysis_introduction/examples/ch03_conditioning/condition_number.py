"""関数の相対条件数を式と数値実験の両方で求める."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np


def relative_condition_number(f: Callable[[float], float], df: Callable[[float], float], x: float) -> float:
    """関数 f の点 x での相対条件数 |x f'(x) / f(x)| を返す.

    Args:
        f: 関数。
        df: f の導関数。
        x: 条件数を求める点（f(x) != 0）。

    Returns:
        相対条件数。
    """
    return abs(x * df(x) / f(x))


def amplification(f: Callable[[float], float], x: float, delta: float = 1e-9) -> float:
    """入力を相対的に delta だけ変えたとき、出力の相対変化が何倍になるかを測る.

    Args:
        f: 関数。
        x: 入力。
        delta: 入力の相対的な摂動の大きさ。

    Returns:
        (出力の相対変化) / (入力の相対変化)。
    """
    x_perturbed = x * (1 + delta)
    rel_in = abs(x_perturbed - x) / abs(x)  # 実際に x に加わった相対変化（丸めを含む）
    rel_out = abs(f(x_perturbed) - f(x)) / abs(f(x))
    return rel_out / rel_in


def main() -> None:
    """いくつかの関数と点について相対条件数を表示する."""
    cases: list[tuple[str, Callable[[float], float], Callable[[float], float], float]] = [
        ("sqrt(x)", math.sqrt, lambda x: 0.5 / math.sqrt(x), 2.0),
        ("exp(x)", math.exp, math.exp, 10.0),
        ("log(x)", math.log, lambda x: 1.0 / x, 1.0001),
        ("x - 1", lambda x: x - 1.0, lambda x: 1.0, 1.0001),
        ("sin(x)", math.sin, math.cos, 3.14159),
        ("tan(x)", math.tan, lambda x: 1.0 / math.cos(x) ** 2, 1.5707),
    ]
    print(f"{'f(x)':>8s} {'x':>9s} {'kappa (formula)':>16s} {'measured':>12s}")
    for name, f, df, x in cases:
        kappa = relative_condition_number(f, df, x)
        print(f"{name:>8s} {x:9.5f} {kappa:16.4e} {amplification(f, x):12.4e}")
    print()
    # 行列の条件数（詳しくは 5 章）: ほぼ平行な 2 直線の交点を求める問題
    A = np.array([[1.0, 1.0], [1.0, 1.0001]])
    b = np.array([2.0, 2.0001])
    db = np.array([0.0, 1e-4])  # 右辺の 2 番目の成分を 0.005 % 変える
    sol = np.linalg.solve(A, b)
    sol_perturbed = np.linalg.solve(A, b + db)
    print(f"cond(A) = {np.linalg.cond(A):.4e}")
    print(f"x               = {sol}")
    print(f"x（右辺を摂動） = {sol_perturbed}")
    rel_b = np.linalg.norm(db) / np.linalg.norm(b)
    rel_x = np.linalg.norm(sol_perturbed - sol) / np.linalg.norm(sol)
    print(f"右辺の相対変化 = {rel_b:.3e}, 解の相対変化 = {rel_x:.3e}, 比 = {rel_x / rel_b:.3e}")


if __name__ == "__main__":
    main()
