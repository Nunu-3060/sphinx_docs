"""割線法で非線形方程式を解く（導関数を使わない）."""

from __future__ import annotations

import math
from collections.abc import Callable


def secant(
    f: Callable[[float], float],
    x0: float,
    x1: float,
    tol: float = 1e-14,
    max_iter: int = 100,
) -> tuple[float, list[float]]:
    """割線法 x_{k+1} = x_k - f(x_k) (x_k - x_{k-1}) / (f(x_k) - f(x_{k-1})) で f(x) = 0 の解を求める.

    Args:
        f: 解を求める関数。
        x0: 1 つ目の初期値。
        x1: 2 つ目の初期値。
        tol: 修正量 |x_{k+1} - x_k| が tol * max(1, |x_{k+1}|) 以下になったら停止する。
        max_iter: 反復回数の上限。

    Returns:
        最後の近似値と、2 つの初期値を含む近似値の履歴。
    """
    history = [x0, x1]
    f0 = f(x0)
    f1 = f(x1)
    for _ in range(max_iter):
        if f1 == f0:
            break  # 割線が水平になり、次の点を決められない（収束して f の値が一致した場合も含む）
        dx = f1 * (x1 - x0) / (f1 - f0)
        x0, f0 = x1, f1
        x1 = x1 - dx
        f1 = f(x1)  # 1 反復あたりの関数の評価は 1 回だけ
        history.append(x1)
        if abs(dx) <= tol * max(1.0, abs(x1)):
            break
    return x1, history


def main() -> None:
    """√2 を割線法で求め、誤差の減り方を表示する."""
    exact = math.sqrt(2.0)
    _, history = secant(lambda x: x * x - 2.0, 1.0, 2.0)
    print("f(x) = x^2 - 2, x0 = 1, x1 = 2")
    print(" k   x_k                 誤差 e_k     log(e_k/e_(k-1)) / log(e_(k-1)/e_(k-2))")
    errors = [abs(x - exact) for x in history]
    for k, x in enumerate(history):
        p = ""
        if k >= 3 and errors[k] > 0.0:
            p = f"{math.log(errors[k] / errors[k - 1]) / math.log(errors[k - 1] / errors[k - 2]):.3f}"
        print(f"{k:2d}  {x:.15f}  {errors[k]:.3e}   {p}")
    print(f"黄金比 (1 + √5) / 2 = {(1.0 + math.sqrt(5.0)) / 2.0:.3f}")


if __name__ == "__main__":
    main()
