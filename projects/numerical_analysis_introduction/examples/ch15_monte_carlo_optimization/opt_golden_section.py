"""黄金分割探索で 1 変数関数の最小点を求める."""

from __future__ import annotations

import math
from collections.abc import Callable

from scipy.optimize import minimize_scalar

INV_PHI = (math.sqrt(5.0) - 1.0) / 2.0  # 1/φ = 0.618...（φ は黄金比）


def golden_section(
    f: Callable[[float], float],
    a: float,
    b: float,
    tol: float = 1e-8,
    max_iter: int = 200,
) -> tuple[float, list[tuple[float, float]]]:
    """区間 [a, b] で単峰な関数 f の最小点を黄金分割探索で求める.

    各反復で区間の長さが 1/φ ≈ 0.618 倍になる。関数値の評価は 1 反復につき 1 回で済む。

    Args:
        f: 目的関数。
        a: 探索区間の左端。
        b: 探索区間の右端。
        tol: 区間の長さがこれ以下になったら止める。
        max_iter: 最大反復回数。

    Returns:
        (最小点の推定値, 各反復の区間 (a, b) のリスト) の組。
    """
    c = b - INV_PHI * (b - a)  # 内分点（左）
    d = a + INV_PHI * (b - a)  # 内分点（右）
    fc, fd = f(c), f(d)
    history = [(a, b)]
    for _ in range(max_iter):
        if b - a <= tol:
            break
        if fc < fd:
            # 最小点は [a, d] にある。古い c が新しい d になる
            b, d, fd = d, c, fc
            c = b - INV_PHI * (b - a)
            fc = f(c)
        else:
            # 最小点は [c, b] にある。古い d が新しい c になる
            a, c, fc = c, d, fd
            d = a + INV_PHI * (b - a)
            fd = f(d)
        history.append((a, b))
    return 0.5 * (a + b), history


def main() -> None:
    """f(x) = e^x - 2x（最小点 log 2）で黄金分割探索を試す."""

    def f(x: float) -> float:
        return math.exp(x) - 2.0 * x

    exact = math.log(2.0)
    x, hist = golden_section(f, 0.0, 2.0, tol=1e-10)
    print("黄金分割探索: f(x) = e^x - 2x、区間 [0, 2]")
    print(f"{'反復':>4} {'区間の長さ':>12} {'前回との比':>10}")
    for k in [0, 1, 2, 3, 10, 20, 30]:
        a, b = hist[k]
        ratio = "" if k == 0 else f"{(b - a) / (hist[k - 1][1] - hist[k - 1][0]):.6f}"
        print(f"{k:>4d} {b - a:>12.4e} {ratio:>10}")
    print(f"反復回数 {len(hist) - 1}、推定値 {x:.12f}、誤差 {abs(x - exact):.2e}")

    # 最小点の近くでは f が平らなので、位置は √ε 程度の精度でしか決まらない
    x2, _ = golden_section(f, 0.0, 2.0, tol=1e-15)
    print(f"tol = 1e-15 を指定した場合の誤差: {abs(x2 - exact):.2e} （√ε = {math.sqrt(2.0**-52):.2e}）")

    res = minimize_scalar(f, bracket=(0.0, 2.0), method="brent")
    print(f"scipy.optimize.minimize_scalar (brent): x = {res.x:.12f}、誤差 {abs(res.x - exact):.2e}、"
          f"関数評価 {res.nfev} 回")


if __name__ == "__main__":
    main()
