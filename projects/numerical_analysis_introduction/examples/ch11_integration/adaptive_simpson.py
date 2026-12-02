"""再帰による適応型シンプソン積分を実装し、一様な分割と比べる."""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, field

import numpy as np

Func = Callable[[float], float]


@dataclass
class AdaptiveResult:
    """適応型積分の結果."""

    value: float  # 積分の近似値
    evaluations: int = 0  # 関数の評価回数
    intervals: list[tuple[float, float]] = field(default_factory=list)  # 最終的に採用した小区間
    depth_limited: bool = False  # 再帰の深さの上限で打ち切った小区間があれば True


def adaptive_simpson(f: Func, a: float, b: float, tol: float = 1e-8, max_depth: int = 50) -> AdaptiveResult:
    """適応型シンプソン則で f の [a, b] での積分を近似する.

    区間 [a, b] のシンプソン則 S と、2 等分した 2 つの小区間のシンプソン則の和 S2 の差から
    誤差を見積もる（S2 の誤差 ≈ (S2 - S) / 15）。見積もりが許容誤差を超える小区間だけを
    再帰的に 2 等分する。許容誤差は分割のたびに半分にして左右に配る。

    Args:
        f: 被積分関数（実数を受け取る）。
        a: 積分区間の左端。
        b: 積分区間の右端。
        tol: 全体の許容誤差（絶対誤差）。
        max_depth: 再帰の深さの上限。

    Returns:
        積分の近似値、関数の評価回数、採用した小区間を持つ AdaptiveResult。
    """
    result = AdaptiveResult(value=0.0)

    def feval(x: float) -> float:
        result.evaluations += 1
        return f(x)

    def simpson(a: float, b: float, fa: float, fm: float, fb: float) -> float:
        return (b - a) / 6.0 * (fa + 4.0 * fm + fb)

    def recurse(a: float, m: float, b: float, fa: float, fm: float, fb: float,
                whole: float, tol: float, depth: int) -> float:
        lm, rm = 0.5 * (a + m), 0.5 * (m + b)
        flm, frm = feval(lm), feval(rm)
        left = simpson(a, m, fa, flm, fm)
        right = simpson(m, b, fm, frm, fb)
        diff = left + right - whole
        if abs(diff) <= 15.0 * tol or depth >= max_depth:
            if depth >= max_depth:
                result.depth_limited = True
            result.intervals.append((a, b))
            # 誤差の見積もりを足して精度を 1 段上げる（リチャードソン補外）
            return left + right + diff / 15.0
        return (recurse(a, lm, m, fa, flm, fm, left, 0.5 * tol, depth + 1)
                + recurse(m, rm, b, fm, frm, fb, right, 0.5 * tol, depth + 1))

    fa, fm, fb = feval(a), feval(0.5 * (a + b)), feval(b)
    whole = simpson(a, b, fa, fm, fb)
    result.value = recurse(a, 0.5 * (a + b), b, fa, fm, fb, whole, tol, 0)
    result.intervals.sort()
    return result


CUSP = 0.3  # 被積分関数の尖点（導関数が発散する点）の位置


def cusp(x: float) -> float:
    """x = 0.3 で導関数が発散する関数 sqrt(|x - 0.3|)."""
    return math.sqrt(abs(x - CUSP))


def cusp_integral() -> float:
    """cusp の [0, 1] での積分の厳密値."""
    return 2.0 / 3.0 * (math.pow(CUSP, 1.5) + math.pow(1.0 - CUSP, 1.5))


def uniform_simpson(n: int) -> float:
    """比較のための、cusp に対する一様な分割の複合シンプソン則（n は偶数）."""
    x = np.linspace(0.0, 1.0, n + 1)
    y = np.sqrt(np.abs(x - CUSP))
    h = 1.0 / n
    return float(h / 3.0 * (y[0] + 4.0 * np.sum(y[1:-1:2]) + 2.0 * np.sum(y[2:-1:2]) + y[-1]))


def main() -> None:
    """許容誤差と実際の誤差・評価回数の関係を、一様な分割と比べて表示する."""
    exact = cusp_integral()
    print(f"∫_0^1 sqrt(|x - 0.3|) dx = {exact:.15f}")
    print("許容誤差 実際の誤差 評価回数 小区間の数 | 一様分割で誤差が許容誤差以下になる評価回数")
    for tol in (1e-4, 1e-6, 1e-8, 1e-10):
        res = adaptive_simpson(cusp, 0.0, 1.0, tol)
        err = abs(res.value - exact)
        # 一様な複合シンプソン則で誤差が tol 以下になる最小の n を 2 倍ずつ探す
        n = 2
        while abs(uniform_simpson(n) - exact) > tol and n < 2**22:
            n *= 2
        uniform = f"{n + 1:8d}" if abs(uniform_simpson(n) - exact) <= tol else f"> {n + 1}"
        print(f"{tol:8.0e} {err:10.1e} {res.evaluations:8d} {len(res.intervals):10d} | {uniform}")
    res = adaptive_simpson(cusp, 0.0, 1.0, 1e-6)
    widths = [b - a for a, b in res.intervals]
    print()
    print(f"tol = 1e-6 での小区間の幅: 最小 {min(widths):.2e}、最大 {max(widths):.2e}")

    # 失敗例: 最初の 5 点がすべて細いピークを外すと、誤差の見積もりが 0 になりすぐに止まる
    def narrow(x: float) -> float:
        return math.exp(-(((x - 0.37) / 0.001) ** 2))

    res = adaptive_simpson(narrow, 0.0, 1.0, 1e-10)
    print()
    print(f"細いピーク exp(-((x-0.37)/0.001)^2): 結果 {res.value:.3e}（正しい値 {0.001 * math.sqrt(math.pi):.3e}）、"
          f"評価回数 {res.evaluations}")


if __name__ == "__main__":
    main()
