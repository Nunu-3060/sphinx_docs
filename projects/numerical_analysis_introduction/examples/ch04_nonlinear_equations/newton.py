"""ニュートン法で非線形方程式を解き、単根での 2 次収束と重根での 1 次収束を確かめる."""

from __future__ import annotations

import math
from collections.abc import Callable


def newton(
    f: Callable[[float], float],
    df: Callable[[float], float],
    x0: float,
    tol: float = 1e-14,
    max_iter: int = 100,
) -> tuple[float, list[float]]:
    """ニュートン法 x_{k+1} = x_k - f(x_k) / f'(x_k) で f(x) = 0 の解を求める.

    Args:
        f: 解を求める関数。
        df: f の導関数。
        x0: 初期値。
        tol: 修正量 |x_{k+1} - x_k| が tol * max(1, |x_{k+1}|) 以下になったら停止する。
        max_iter: 反復回数の上限。

    Returns:
        最後の近似値と、初期値を含む近似値の履歴。

    Raises:
        ZeroDivisionError: 導関数の値が 0 になった場合。
    """
    history = [x0]
    x = x0
    for _ in range(max_iter):
        d = df(x)
        if d == 0.0:
            raise ZeroDivisionError(f"x = {x} で f'(x) = 0 になった。")
        dx = f(x) / d
        x = x - dx
        history.append(x)
        if abs(dx) <= tol * max(1.0, abs(x)):
            break
    return x, history


def main() -> None:
    """√2 の計算（単根）と、重根をもつ方程式での収束を比べる."""
    exact = math.sqrt(2.0)
    _, history = newton(lambda x: x * x - 2.0, lambda x: 2.0 * x, 1.0)
    print("例 1: f(x) = x^2 - 2, x0 = 1（単根）")
    print(" k   x_k                 誤差 e_k     e_k / e_(k-1)^2")
    for k, x in enumerate(history):
        e = abs(x - exact)
        prev = abs(history[k - 1] - exact) if k > 0 else 0.0
        ratio = f"{e / prev**2:.4f}" if prev > 0.0 and e > 0.0 else ""
        print(f"{k:2d}  {x:.15f}  {e:.3e}   {ratio}")
    print(f"理論値 |f''(x*) / (2 f'(x*))| = 1 / (2√2) = {1.0 / (2.0 * exact):.4f}")
    print()

    # 例 2: x = 1 が 2 重根の f(x) = (x - 1)^2 (x + 2)
    def f2(x: float) -> float:
        return (x - 1.0) ** 2 * (x + 2.0)

    def df2(x: float) -> float:
        return 2.0 * (x - 1.0) * (x + 2.0) + (x - 1.0) ** 2

    _, history2 = newton(f2, df2, 2.0, tol=1e-10)
    print("例 2: f(x) = (x - 1)^2 (x + 2), x0 = 2（x = 1 は 2 重根）")
    print(" k   x_k                 誤差 e_k     e_k / e_(k-1)")
    for k, x in enumerate(history2[:12]):
        e = abs(x - 1.0)
        ratio = f"{e / abs(history2[k - 1] - 1.0):.4f}" if k > 0 else ""
        print(f"{k:2d}  {x:.15f}  {e:.3e}   {ratio}")
    print(f"反復回数: {len(history2) - 1}, 最終誤差: {abs(history2[-1] - 1.0):.3e}")


if __name__ == "__main__":
    main()
