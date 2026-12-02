"""複合台形則・複合シンプソン則とニュートン・コーツ公式の重みを調べる."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy.integrate import newton_cotes

Array = npt.NDArray[np.float64]
# 配列を受け取り、各要素での関数値の配列を返す関数の型
VecFunc = Callable[[Array], Array]


def trapezoid(f: VecFunc, a: float, b: float, n: int) -> float:
    """複合台形則で f の [a, b] での積分を近似する（誤差 O(h^2)）.

    Args:
        f: 被積分関数（配列を受け取る）。
        a: 積分区間の左端。
        b: 積分区間の右端。
        n: 小区間の数（刻み幅 h = (b - a) / n）。

    Returns:
        積分の近似値。
    """
    x = np.linspace(a, b, n + 1)
    y = f(x)
    h = (b - a) / n
    return float(h * (np.sum(y) - 0.5 * (y[0] + y[-1])))


def midpoint(f: VecFunc, a: float, b: float, n: int) -> float:
    """複合中点則で積分を近似する（誤差 O(h^2)、端点で関数を評価しない）."""
    h = (b - a) / n
    x = np.linspace(a + 0.5 * h, b - 0.5 * h, n)  # 各小区間の中点
    return float(h * np.sum(f(x)))


def simpson(f: VecFunc, a: float, b: float, n: int) -> float:
    """複合シンプソン則で積分を近似する（誤差 O(h^4)）.

    Args:
        f: 被積分関数（配列を受け取る）。
        a: 積分区間の左端。
        b: 積分区間の右端。
        n: 小区間の数（偶数。2 つの小区間ごとに放物線で近似する）。

    Returns:
        積分の近似値。
    """
    if n % 2 != 0:
        raise ValueError("シンプソン則の小区間の数 n は偶数でなければならない")
    x = np.linspace(a, b, n + 1)
    y = f(x)
    h = (b - a) / n
    return float(h / 3.0 * (y[0] + 4.0 * np.sum(y[1:-1:2]) + 2.0 * np.sum(y[2:-1:2]) + y[-1]))


def newton_cotes_weights(m: int) -> Array:
    """[0, 1] を m 等分した m + 1 点の閉じたニュートン・コーツ公式の重みを求める.

    x^k（k = 0, ..., m）を厳密に積分するという条件 sum_j w_j x_j^k = 1 / (k + 1) を解く。

    Args:
        m: 公式の次数（点の数は m + 1）。

    Returns:
        重みの配列（和は 1）。
    """
    x = np.linspace(0.0, 1.0, m + 1)
    vandermonde = np.vander(x, increasing=True).T  # (k, j) 成分が x_j^k
    moments = 1.0 / np.arange(1, m + 2)
    return np.asarray(np.linalg.solve(vandermonde, moments), dtype=np.float64)


def newton_cotes_rule(f: VecFunc, a: float, b: float, m: int) -> float:
    """区間全体に 1 つの m 次のニュートン・コーツ公式を適用する（複合にしない）."""
    w = newton_cotes_weights(m)
    x = np.linspace(a, b, m + 1)
    return float((b - a) * np.dot(w, f(x)))


def main() -> None:
    """誤差の次数、ニュートン・コーツ公式の重み、高次の公式の破綻を調べる."""
    exact = math.e - 1.0  # ∫_0^1 e^x dx
    print("∫_0^1 e^x dx の誤差")
    print(f"{'n':>5} {'台形則':>10} {'次数':>5} {'中点則':>10} {'シンプソン則':>12} {'次数':>5}")
    prev: tuple[float, float] | None = None
    for n in (2, 4, 8, 16, 32, 64, 128):
        et = abs(trapezoid(np.exp, 0.0, 1.0, n) - exact)
        em = abs(midpoint(np.exp, 0.0, 1.0, n) - exact)
        es = abs(simpson(np.exp, 0.0, 1.0, n) - exact)
        pt, ps = ("", "") if prev is None else (f"{math.log2(prev[0] / et):.2f}", f"{math.log2(prev[1] / es):.2f}")
        print(f"{n:5d} {et:10.3e} {pt:>5} {em:10.3e} {es:12.3e} {ps:>5}")
        prev = (et, es)

    print()
    print("閉じたニュートン・コーツ公式の重み（[0, 1] 上）")
    for m in (1, 2, 4, 8):
        w = newton_cotes_weights(m)
        print(f"m = {m}: " + " ".join(f"{v:+.4f}" for v in w))
    an, _ = newton_cotes(8, 1)
    print(f"scipy.integrate.newton_cotes(8) との差: {np.max(np.abs(an / 8 - newton_cotes_weights(8))):.1e}")
    print()
    print(f"{'m':>3} {'最小の重み':>10} {'重みの絶対値の和':>16}")
    for m in range(1, 15):
        w = newton_cotes_weights(m)
        print(f"{m:3d} {w.min():10.4f} {np.sum(np.abs(w)):16.4f}")

    print()

    def runge(x: Array) -> Array:
        return 1.0 / (1.0 + 25.0 * x**2)

    exact_r = 0.4 * math.atan(5.0)  # ∫_{-1}^{1} 1/(1+25x^2) dx
    print("∫_{-1}^{1} 1/(1+25x^2) dx の誤差（同じ m + 1 点を使う）")
    print(f"{'m':>3} {'ニュートン・コーツ':>18} {'複合台形則':>12}")
    for m in (2, 4, 6, 8, 10, 12, 14):
        e_nc = abs(newton_cotes_rule(runge, -1.0, 1.0, m) - exact_r)
        e_tr = abs(trapezoid(runge, -1.0, 1.0, m) - exact_r)
        print(f"{m:3d} {e_nc:18.3e} {e_tr:12.3e}")


if __name__ == "__main__":
    main()
