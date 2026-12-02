"""問 9.5: 初期値が悪いときのガウス・ニュートン法と、直線探索で減衰させた方法を比べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy.optimize import least_squares

Array = npt.NDArray[np.float64]
VectorFunc = Callable[[Array], Array]


def make_problem() -> tuple[VectorFunc, VectorFunc]:
    """9 章の本文と同じデータ（y = 2 exp(-1.3 t) + 0.5 に雑音）の残差とヤコビ行列を返す."""
    rng = np.random.default_rng(0)
    t = np.linspace(0.0, 4.0, 30)
    y = 2.0 * np.exp(-1.3 * t) + 0.5 + 0.05 * rng.standard_normal(t.size)

    def r(p: Array) -> Array:
        res: Array = p[0] * np.exp(-p[1] * t) + p[2] - y
        return res

    def J(p: Array) -> Array:
        e = np.exp(-p[1] * t)
        return np.column_stack([e, -p[0] * t * e, np.ones_like(t)])

    return r, J


def gauss_newton(r: VectorFunc, J: VectorFunc, p0: Array, damped: bool, max_iter: int = 100) -> tuple[Array, int]:
    """ガウス・ニュートン法（damped = True なら直線探索で更新量を半分ずつ縮める）.

    Args:
        r: 残差を返す関数。
        J: ヤコビ行列を返す関数。
        p0: 初期値。
        damped: 残差の 2 乗和が減るまで刻み alpha を 1, 1/2, 1/4, ... と縮めるかどうか。
        max_iter: 反復回数の上限。

    Returns:
        (推定値, 反復回数)。
    """
    p = p0.copy()
    for k in range(1, max_iter + 1):
        rk = r(p)
        d = np.linalg.lstsq(J(p), -rk, rcond=None)[0]
        alpha = 1.0
        if damped:
            f0 = float(rk @ rk)
            with np.errstate(over="ignore", invalid="ignore"):
                while alpha > 1e-10:
                    rn = r(p + alpha * d)
                    if float(rn @ rn) < f0:  # 残差の 2 乗和が減れば受け入れる（inf や nan なら縮める）
                        break
                    alpha *= 0.5
        p = p + alpha * d
        if not np.all(np.isfinite(p)) or np.linalg.norm(alpha * d) < 1e-10 * (1.0 + np.linalg.norm(p)):
            return p, k
    return p, max_iter


def main() -> None:
    """いくつかの初期値で 3 つの方法の結果を比べる."""
    r, J = make_problem()
    print(f"{'初期値 (a, b, c)':<18s} {'方法':<14s} {'反復':>4s} {'a':>10s} {'b':>10s} {'c':>10s} {'残差ノルム':>12s}")
    for p0 in ([1.0, 0.5, 0.0], [1.0, 3.0, 0.0], [1.0, 5.0, 0.0], [1.0, 0.0, 1.0]):
        x0 = np.array(p0)
        label = str(tuple(p0))
        with np.errstate(over="ignore", invalid="ignore"):
            results = [("GN", *gauss_newton(r, J, x0, damped=False)), ("減衰 GN", *gauss_newton(r, J, x0, damped=True))]
        sol = least_squares(r, x0, jac=J, method="lm")
        results.append(("LM（SciPy）", sol.x, sol.nfev))
        for name, p, it in results:
            with np.errstate(over="ignore", invalid="ignore"):
                rn = float(np.linalg.norm(r(p)))
            print(f"{label:<18s} {name:<14s} {it:4d} {p[0]:10.5f} {p[1]:10.5f} {p[2]:10.5f} {rn:12.5e}")
    print("（LM の反復の欄は関数の評価回数）")


if __name__ == "__main__":
    main()
