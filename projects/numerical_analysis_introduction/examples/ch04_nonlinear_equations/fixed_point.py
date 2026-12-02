"""不動点反復で非線形方程式を解き、書き換え方による収束・発散の違いを調べる."""

from __future__ import annotations

import math
from collections.abc import Callable


def fixed_point(
    g: Callable[[float], float], x0: float, tol: float = 1e-12, max_iter: int = 200
) -> tuple[float, list[float]]:
    """不動点反復 x_{k+1} = g(x_k) で x = g(x) の解を求める.

    Args:
        g: 反復関数。
        x0: 初期値。
        tol: 連続する近似値の差 |x_{k+1} - x_k| がこれより小さくなったら停止する。
        max_iter: 反復回数の上限。

    Returns:
        最後の近似値と、初期値を含む近似値の履歴。収束しなかった場合も履歴を返す。
    """
    history = [x0]
    x = x0
    for _ in range(max_iter):
        x_new = g(x)
        history.append(x_new)
        if not math.isfinite(x_new) or abs(x_new) > 1e100:
            break  # 発散した
        if abs(x_new - x) < tol:
            return x_new, history
        x = x_new
    return history[-1], history


def main() -> None:
    """x = cos x と、x^2 - 2 = 0 の 3 通りの書き換えを試す."""
    # 例 1: x = cos x（解は約 0.739）
    root, history = fixed_point(math.cos, 1.0)
    exact = 0.7390851332151607
    print("例 1: g(x) = cos x, x0 = 1")
    print(" k   x_k                 誤差 e_k     e_k / e_(k-1)")
    for k in range(0, 9):
        e = abs(history[k] - exact)
        ratio = "" if k == 0 else f"{e / abs(history[k - 1] - exact):.4f}"
        print(f"{k:2d}  {history[k]:.15f}  {e:.3e}   {ratio}")
    print(f"反復回数: {len(history) - 1}, 近似解: {root:.15f}")
    print(f"|g'(x*)| = |sin x*| = {abs(math.sin(exact)):.4f}")
    print()

    # 例 2: x^2 - 2 = 0 を x = g(x) に書き換える 3 通り
    s = math.sqrt(2.0)
    rewrites: list[tuple[str, Callable[[float], float], float]] = [
        ("g1(x) = 2 / x", lambda x: 2.0 / x, -2.0 / s**2),
        ("g2(x) = x - (x^2 - 2) / 2", lambda x: x - (x * x - 2.0) / 2.0, 1.0 - s),
        ("g3(x) = x + (x^2 - 2)", lambda x: x + (x * x - 2.0), 1.0 + 2.0 * s),
    ]
    print("例 2: x^2 - 2 = 0 の書き換え（x0 = 1.5）")
    for name, g, dg in rewrites:
        _, hist = fixed_point(g, 1.5, max_iter=60)
        first = ", ".join(f"{v:.4g}" for v in hist[:6])
        print(f"{name:26s}  g'(√2) = {dg:+.4f}  x_0..x_5 = {first}")
        print(f"{'':26s}  反復 {len(hist) - 1} 回後の誤差 = {abs(hist[-1] - s):.3e}")


if __name__ == "__main__":
    main()
