"""反復法の停止条件（更新量・残差・最大反復回数）と、残差と誤差の違いを示す."""

from __future__ import annotations

import math
from collections.abc import Callable


def newton_with_stopping(f: Callable[[float], float], df: Callable[[float], float], x0: float,
                         rtol: float = 1e-12, atol: float = 1e-15, ftol: float = 0.0,
                         max_iter: int = 50) -> tuple[float, int, str]:
    """停止条件を明示したニュートン法.

    次のいずれかで停止する。
    (1) 更新量 |x_{k+1} - x_k| <= atol + rtol |x_{k+1}|
    (2) 残差 |f(x_{k+1})| <= ftol
    (3) 反復回数が max_iter に達した（収束しなかったと報告する）

    Args:
        f: 根を求める関数。
        df: f の導関数。
        x0: 初期値。
        rtol: 更新量に対する相対許容誤差。
        atol: 更新量に対する絶対許容誤差（根が 0 に近い場合のため）。
        ftol: 残差に対する許容値（0 なら残差では止めない）。
        max_iter: 最大反復回数。

    Returns:
        (近似解, 反復回数, 停止した理由)。
    """
    x = x0
    for k in range(1, max_iter + 1):
        x_new = x - f(x) / df(x)
        if abs(x_new - x) <= atol + rtol * abs(x_new):
            return x_new, k, "更新量が許容誤差以下"
        if abs(f(x_new)) <= ftol:
            return x_new, k, "残差が許容値以下"
        x = x_new
    return x, max_iter, "最大反復回数に到達（未収束）"


def cubic_expanded(x: float) -> float:
    """(x - 1)^3 を展開した形 x^3 - 3x^2 + 3x - 1 で計算する."""
    return ((x - 3.0) * x + 3.0) * x - 1.0


def main() -> None:
    """停止条件の働きと、残差と誤差の違いを表示する."""
    print("例 1: f(x) = x^2 - 2 に停止条件付きのニュートン法を使う")
    for x0, max_iter in [(1.0, 50), (1e6, 50), (1e6, 10)]:
        x, k, reason = newton_with_stopping(lambda t: t * t - 2.0, lambda t: 2.0 * t, x0, max_iter=max_iter)
        print(f"  x0 = {x0:8.1e}, max_iter = {max_iter:2d}: x = {x:.16f}, 反復 {k:2d} 回, {reason}")
    print()
    print("例 2: (x - 1)^3 を展開した形で計算した残差と、根 x* = 1 からの誤差")
    print(f"{'x':>14s} {'error |x - 1|':>14s} {'residual |f(x)|':>16s}")
    for d in [1e-2, 1e-3, 1e-4, 1e-5, 1e-6]:
        x = 1.0 + d
        print(f"{x:14.8f} {abs(x - 1.0):14.3e} {abs(cubic_expanded(x)):16.3e}")
    print()
    print("例 3: 同じ根を持つ f(x) と 1e-10 f(x) では、残差の大きさが 1e-10 倍違う")
    x = 1.5
    print(f"  x = {x}: |x^2 - 2| = {abs(x * x - 2):.3e}, |1e-10 (x^2 - 2)| = {abs(1e-10 * (x * x - 2)):.3e}")
    print(f"  誤差 |x - sqrt(2)| = {abs(x - math.sqrt(2)):.3e}")


if __name__ == "__main__":
    main()
