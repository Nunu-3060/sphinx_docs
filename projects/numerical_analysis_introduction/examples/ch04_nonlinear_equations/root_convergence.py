"""二分法・不動点反復・ニュートン法・割線法の収束の速さを比べ、収束次数を数値的に推定する."""

from __future__ import annotations

import math

from bisection import bisection
from fixed_point import fixed_point
from newton import newton
from secant import secant

# 比べる問題: f(x) = x - cos x = 0（不動点反復では x = cos x）
EXACT = 0.7390851332151607  # 真の解（倍精度で正しく丸めた値）


def f(x: float) -> float:
    """解を求める関数 f(x) = x - cos x."""
    return x - math.cos(x)


def df(x: float) -> float:
    """f の導関数 f'(x) = 1 + sin x."""
    return 1.0 + math.sin(x)


def error_histories() -> dict[str, list[float]]:
    """4 つの手法を同じ問題に適用し、各反復の誤差 |x_k - x*| を返す.

    Returns:
        手法の名前から誤差の列への辞書。誤差が 0 になった反復があれば、その反復までを含める。
    """
    _, hist_bis = bisection(f, 0.0, 1.0, tol=1e-15)
    _, hist_fix = fixed_point(math.cos, 1.0, tol=1e-15)
    _, hist_new = newton(f, df, 1.0)
    _, hist_sec = secant(f, 0.0, 1.0)
    result: dict[str, list[float]] = {}
    for name, hist in [("二分法", hist_bis), ("不動点反復", hist_fix), ("ニュートン法", hist_new), ("割線法", hist_sec)]:
        errors: list[float] = []
        for x in hist:
            e = abs(x - EXACT)
            errors.append(e)
            if e == 0.0:
                break
        result[name] = errors
    return result


def order_estimates(errors: list[float]) -> list[float]:
    """連続する 3 つの誤差から収束次数 p を推定する.

    p_k = log(e_{k+1} / e_k) / log(e_k / e_{k-1}) を計算する。

    Args:
        errors: 誤差の列。値が 0 の要素は除いて計算する。

    Returns:
        推定した収束次数の列（0 を除いた誤差の個数より 2 少ない）。
    """
    nonzero = [e for e in errors if e > 0.0]
    return [
        math.log(nonzero[k + 1] / nonzero[k]) / math.log(nonzero[k] / nonzero[k - 1])
        for k in range(1, len(nonzero) - 1)
    ]


def main() -> None:
    """誤差の推移と収束次数の推定値を表示する."""
    histories = error_histories()
    for name, errors in histories.items():
        print(f"{name}: 誤差が 1e-12 を下回るまでの反復回数 = {next(k for k, e in enumerate(errors) if e < 1e-12)}")
    print()
    print("ニュートン法・割線法の誤差と収束次数の推定値 p_k")
    for name in ("ニュートン法", "割線法"):
        errors = histories[name]
        p = order_estimates(errors)
        print(f"[{name}]")
        print(" k   誤差 e_k     p_k")
        for k, e in enumerate(errors):
            pk = f"{p[k - 1]:.3f}" if 1 <= k <= len(p) else ""
            print(f"{k:2d}  {e:.3e}   {pk}")
    print()
    print("1 次収束の手法の 1 反復あたりの誤差の縮小率 (e_35 / e_5)^(1/30)")
    for name in ("二分法", "不動点反復"):
        errors = histories[name]
        print(f"{name}: {(errors[35] / errors[5]) ** (1.0 / 30.0):.4f}")
    print(f"参考: |g'(x*)| = sin x* = {math.sin(EXACT):.4f}")


if __name__ == "__main__":
    main()
