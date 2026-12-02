"""二分法で非線形方程式を解く."""

from __future__ import annotations

import math
from collections.abc import Callable


def bisection(
    f: Callable[[float], float], a: float, b: float, tol: float = 1e-12, max_iter: int = 200
) -> tuple[float, list[float]]:
    """二分法で区間 [a, b] にある f(x) = 0 の解を求める.

    Args:
        f: 解を求める関数。
        a: 区間の左端。
        b: 区間の右端。f(a) と f(b) は異符号でなければならない。
        tol: 区間の幅の半分がこれより小さくなったら停止する。
        max_iter: 反復回数の上限。

    Returns:
        解の近似値と、各反復の中点の履歴。
    """
    fa = f(a)
    fb = f(b)
    if fa == 0.0:
        return a, [a]
    if fb == 0.0:
        return b, [b]
    if (fa < 0.0) == (fb < 0.0):
        raise ValueError("f(a) と f(b) が同符号なので、区間に解があることを保証できない。")
    history: list[float] = []
    for _ in range(max_iter):
        # (a + b) / 2 より a + (b - a) / 2 のほうが、区間が狭いときに中点が区間の外に出にくい
        c = a + (b - a) / 2
        history.append(c)
        fc = f(c)
        if fc == 0.0 or (b - a) / 2 < tol:
            return c, history
        # 符号の比較で判定する（fa * fc の積はアンダーフローする恐れがある）
        if (fa < 0.0) == (fc < 0.0):
            a, fa = c, fc
        else:
            b = c
    return history[-1], history


def main() -> None:
    """x^2 - 2 = 0 の正の解（√2）を区間 [1, 2] で求める."""
    exact = math.sqrt(2.0)
    root, history = bisection(lambda x: x * x - 2.0, 1.0, 2.0, tol=1e-10)
    print(" k        中点 c_k            誤差 |c_k - √2|   区間幅の半分")
    for k, c in enumerate(history):
        if k < 8 or k >= len(history) - 3:
            half_width = 1.0 / 2 ** (k + 1)
            print(f"{k + 1:2d}  {c:.15f}  {abs(c - exact):.3e}        {half_width:.3e}")
        elif k == 8:
            print(" …")
    print(f"反復回数: {len(history)}")
    print(f"近似解:   {root:.15f}")
    print(f"誤差:     {abs(root - exact):.3e}")


if __name__ == "__main__":
    main()
