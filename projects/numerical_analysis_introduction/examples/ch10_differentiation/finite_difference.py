"""差分公式（前進・後退・中心・4 次・2 階微分）で導関数を近似し、刻み幅と誤差の関係を調べる."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt

# 実数を受け取り実数を返す関数の型
Func = Callable[[float], float]
# 差分公式の型: (f, x, h) -> 近似値
Formula = Callable[[Func, float, float], float]

EPS = float(np.finfo(np.float64).eps)  # 計算機イプシロン（約 2.2e-16）


def forward_diff(f: Func, x: float, h: float) -> float:
    """前進差分で f'(x) を近似する（打ち切り誤差 O(h)）.

    Args:
        f: 微分する関数。
        x: 微分する点。
        h: 刻み幅（正）。

    Returns:
        f'(x) の近似値。
    """
    return (f(x + h) - f(x)) / h


def backward_diff(f: Func, x: float, h: float) -> float:
    """後退差分で f'(x) を近似する（打ち切り誤差 O(h)）."""
    return (f(x) - f(x - h)) / h


def central_diff(f: Func, x: float, h: float) -> float:
    """中心差分で f'(x) を近似する（打ち切り誤差 O(h^2)）."""
    return (f(x + h) - f(x - h)) / (2.0 * h)


def central_diff4(f: Func, x: float, h: float) -> float:
    """5 点の中心差分で f'(x) を近似する（打ち切り誤差 O(h^4)）."""
    return (-f(x + 2.0 * h) + 8.0 * f(x + h) - 8.0 * f(x - h) + f(x - 2.0 * h)) / (12.0 * h)


def second_diff(f: Func, x: float, h: float) -> float:
    """2 階微分の中心差分で f''(x) を近似する（打ち切り誤差 O(h^2)）."""
    return (f(x + h) - 2.0 * f(x) + f(x - h)) / (h * h)


def error_curve(formula: Formula, f: Func, x: float, exact: float,
                hs: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """刻み幅の列 hs それぞれについて差分公式の絶対誤差を計算する.

    Args:
        formula: 差分公式（forward_diff など）。
        f: 微分する関数。
        x: 微分する点。
        exact: 導関数の厳密値。
        hs: 刻み幅の配列。

    Returns:
        各刻み幅での絶対誤差の配列。
    """
    return np.array([abs(formula(f, x, float(h)) - exact) for h in hs])


def fd_weights(offsets: list[int], order: int) -> npt.NDArray[np.float64]:
    """未定係数法で差分公式の係数を求める.

    f^(order)(x) ≈ (1 / h^order) * sum_k c_k f(x + offsets[k] h) となる係数 c_k を、
    テイラー展開の h^m の係数を比べた条件 sum_k c_k s_k^m / m! = (m == order) から求める。

    Args:
        offsets: 関数を評価する点の位置（h を単位とする整数。例: [-1, 0, 1]）。
        order: 求める導関数の階数。

    Returns:
        係数 c_k の配列。
    """
    s = np.array(offsets, dtype=np.float64)
    m = np.arange(len(offsets))
    a = s[np.newaxis, :] ** m[:, np.newaxis]  # (m, k) 成分が s_k^m
    rhs = np.zeros(len(offsets))
    rhs[order] = math.factorial(order)
    return np.asarray(np.linalg.solve(a, rhs), dtype=np.float64)


def optimal_steps(f0: float, f2: float, f3: float, f4: float, f5: float) -> dict[str, float]:
    """丸め誤差と打ち切り誤差の和を最小にする刻み幅の理論値を返す.

    Args:
        f0: |f(x)|。
        f2: |f''(x)|。
        f3: |f'''(x)|。
        f4: |f''''(x)|。
        f5: |f^(5)(x)|。

    Returns:
        公式の名前から最適な刻み幅への辞書。
    """
    return {
        "前進差分": 2.0 * math.sqrt(EPS * f0 / f2),
        "中心差分": (3.0 * EPS * f0 / f3) ** (1.0 / 3.0),
        "4 次の中心差分": (11.25 * EPS * f0 / f5) ** (1.0 / 5.0),
        "2 階微分の中心差分": (48.0 * EPS * f0 / f4) ** (1.0 / 4.0),
    }


def main() -> None:
    """f(x) = sin x の x = 1 での微分を各公式で近似し、誤差を表示する."""
    f = math.sin
    x = 1.0
    d1 = math.cos(x)  # f'(1)
    d2 = -math.sin(x)  # f''(1)

    hs = np.logspace(-1, -12, 12)
    rows = {
        "前進": error_curve(forward_diff, f, x, d1, hs),
        "後退": error_curve(backward_diff, f, x, d1, hs),
        "中心": error_curve(central_diff, f, x, d1, hs),
        "4 次": error_curve(central_diff4, f, x, d1, hs),
        "2 階": error_curve(second_diff, f, x, d2, hs),
    }
    print("f(x) = sin x, x = 1 での絶対誤差")
    print(f"{'h':>8} " + " ".join(f"{name:>10}" for name in rows))
    for i, h in enumerate(hs):
        print(f"{h:8.0e} " + " ".join(f"{err[i]:10.2e}" for err in rows.values()))

    # 打ち切り誤差が支配的な範囲（h = 0.1 と 0.01）で、誤差の比から次数を見積もる
    print()
    print("h = 0.1 -> 0.01 での誤差の比から見積もった次数")
    for name, err in rows.items():
        print(f"  {name}: {math.log10(err[0] / err[1]):.2f}")

    # 未定係数法で求めた差分公式の係数
    print()
    print("未定係数法で求めた差分公式の係数")
    for offsets, order in (([-1, 0, 1], 1), ([-1, 0, 1], 2), ([0, 1, 2], 1), ([-2, -1, 0, 1, 2], 1)):
        coef = np.round(fd_weights(offsets, order), 12) + 0.0  # 表示用に丸めて -0 を 0 にする
        print(f"  {order} 階微分、点 {offsets}: " + " ".join(f"{v:+.6f}" for v in coef))

    # 最適な刻み幅の理論値と、その刻み幅での誤差（理論の見積もりと実際の値）
    print()
    s, c = abs(math.sin(x)), abs(math.cos(x))
    theory = optimal_steps(f0=s, f2=s, f3=c, f4=s, f5=c)
    # 誤差の見積もり E(h) = 打ち切り誤差 + 丸め誤差（本文の式を参照）
    bounds: dict[str, Callable[[float], float]] = {
        "前進差分": lambda h: h / 2 * s + 2 * EPS * s / h,
        "中心差分": lambda h: h**2 / 6 * c + EPS * s / h,
        "4 次の中心差分": lambda h: h**4 / 30 * c + 1.5 * EPS * s / h,
        "2 階微分の中心差分": lambda h: h**2 / 12 * s + 4 * EPS * s / h**2,
    }
    formulas: dict[str, tuple[Formula, float]] = {
        "前進差分": (forward_diff, d1),
        "中心差分": (central_diff, d1),
        "4 次の中心差分": (central_diff4, d1),
        "2 階微分の中心差分": (second_diff, d2),
    }
    print("最適な刻み幅 h* とそこでの誤差")
    print(f"{'h*':>9} {'E(h*)':>9} {'実際の誤差':>9}  公式")
    for name, (formula, exact) in formulas.items():
        hopt = theory[name]
        e = abs(formula(f, x, hopt) - exact)
        print(f"{hopt:9.1e} {bounds[name](hopt):9.1e} {e:14.1e}  {name}")


if __name__ == "__main__":
    main()
