"""scipy.optimize.minimize の手法を比べ、制約付きの最小化も試す."""

from __future__ import annotations

import warnings

import numpy as np
import numpy.typing as npt
from scipy.optimize import (
    Bounds,
    NonlinearConstraint,
    OptimizeResult,
    minimize,
    rosen,
    rosen_der,
    rosen_hess,
)

FloatArray = npt.NDArray[np.float64]


def compare_methods(n: int) -> None:
    """n 次元のローゼンブロック関数を、いくつかの手法で最小化して比べる.

    Args:
        n: 次元。
    """
    x0 = np.full(n, -1.0)
    x0[1::2] = 1.0  # (-1, 1, -1, 1, ...) から始める
    x_star = np.ones(n)
    cases: list[tuple[str, dict[str, object]]] = [
        ("Nelder-Mead", {"options": {"maxiter": 20000, "maxfev": 20000, "xatol": 1e-8, "fatol": 1e-12}}),
        ("Powell", {}),
        ("CG", {"jac": rosen_der}),
        ("BFGS", {"jac": rosen_der}),
        ("L-BFGS-B", {"jac": rosen_der}),
        ("Newton-CG", {"jac": rosen_der, "hess": rosen_hess}),
        ("trust-constr", {"jac": rosen_der, "hess": rosen_hess}),
    ]
    print(f"{n} 次元のローゼンブロック関数")
    print(f"{'手法':<13} {'成功':>4} {'反復':>6} {'関数評価':>8} {'勾配評価':>8} {'最小点との距離':>14}")
    for method, kwargs in cases:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            res: OptimizeResult = minimize(rosen, x0, method=method, **kwargs)  # type: ignore[call-overload]
        njev = getattr(res, "njev", 0)
        err = np.linalg.norm(res.x - x_star)
        print(f"{method:<13} {str(bool(res.success)):>4} {res.nit:>6d} {res.nfev:>8d} {njev:>8d} {err:>14.2e}")


def constrained_example() -> None:
    """単位円板 x^2 + y^2 <= 1 の中でローゼンブロック関数を最小化する."""
    x0 = np.array([0.0, 0.0])

    def disk(x: FloatArray) -> FloatArray:
        return np.array([x[0] ** 2 + x[1] ** 2], dtype=np.float64)

    # 制約 c(x) = x^2 + y^2 <= 1 を NonlinearConstraint（下限 <= c(x) <= 上限）で表す
    nlc = NonlinearConstraint(disk, -np.inf, 1.0)
    res1 = minimize(rosen, x0, jac=rosen_der, method="SLSQP", constraints=[nlc])
    res2 = minimize(rosen, x0, jac=rosen_der, hess=rosen_hess, method="trust-constr", constraints=[nlc])
    # 箱型の制約（変数の上下限）だけなら L-BFGS-B が使える
    res3 = minimize(rosen, x0, jac=rosen_der, method="L-BFGS-B", bounds=Bounds([-2.0, -2.0], [0.5, 2.0]))
    print()
    print("制約付きの最小化（初期値 (0, 0)）")
    for name, res in [("SLSQP（円板）", res1), ("trust-constr（円板）", res2), ("L-BFGS-B（x <= 0.5）", res3)]:
        print(f"  {name:<20} x = ({res.x[0]:.6f}, {res.x[1]:.6f})  f = {res.fun:.6e}  "
              f"x^2 + y^2 = {disk(res.x)[0]:.6f}")


def main() -> None:
    """手法の比較と制約付きの例を実行する."""
    compare_methods(2)
    print()
    compare_methods(20)
    constrained_example()


if __name__ == "__main__":
    main()
