"""SciPy の brentq・root_scalar・root で非線形方程式を解く."""

from __future__ import annotations

import math

import numpy as np
import numpy.typing as npt
from scipy import optimize


def f(x: float) -> float:
    """解を求める関数 f(x) = x - cos x."""
    return x - math.cos(x)


def df(x: float) -> float:
    """f の導関数."""
    return 1.0 + math.sin(x)


def F(v: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """連立方程式の例: 円 x^2 + y^2 = 4 と双曲線 xy = 1."""
    x, y = v
    return np.array([x * x + y * y - 4.0, x * y - 1.0])


def main() -> None:
    """1 変数・多変数の方程式を SciPy の関数で解く."""
    # brentq: 符号の変わる区間を与える（最も手堅い）
    x, info = optimize.brentq(f, 0.0, 1.0, xtol=1e-14, full_output=True)
    print(f"brentq:         x = {x:.16f}, 反復 {info.iterations:2d} 回, 関数の評価 {info.function_calls:2d} 回")

    # root_scalar: 手法を選んで呼び出す（同じ結果の型 RootResults を返す）
    results = [
        ("bisect", optimize.root_scalar(f, method="bisect", bracket=(0.0, 1.0), xtol=1e-14)),
        ("brentq", optimize.root_scalar(f, method="brentq", bracket=(0.0, 1.0), xtol=1e-14)),
        ("newton", optimize.root_scalar(f, method="newton", x0=1.0, fprime=df, xtol=1e-14)),
        ("secant", optimize.root_scalar(f, method="secant", x0=0.0, x1=1.0, xtol=1e-14)),
    ]
    for method, sol in results:
        print(
            f"root_scalar({method:6s}): x = {sol.root:.16f}, 反復 {sol.iterations:2d} 回, "
            f"関数の評価 {sol.function_calls:2d} 回, 収束 {sol.converged}"
        )

    # root: 多変数の方程式（既定は MINPACK の hybr 法。ヤコビ行列は差分で近似される）
    res = optimize.root(F, np.array([2.0, 0.0]))
    print(f"root(hybr):     x = {res.x}, 成功 {res.success}, F の評価 {res.nfev} 回")
    print(f"                ||F(x)|| = {np.linalg.norm(F(res.x)):.3e}")


if __name__ == "__main__":
    main()
