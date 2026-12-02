"""チェビシェフ多項式で関数を近似し、係数の減衰と誤差、基底による条件数の違いを調べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from numpy.polynomial import Chebyshev
from numpy.polynomial import chebyshev as C

Array = npt.NDArray[np.float64]
Func = Callable[[Array], Array]


def f_exp(x: Array) -> Array:
    """解析的な関数 exp(x)."""
    y: Array = np.exp(x)
    return y


def f_runge(x: Array) -> Array:
    """ルンゲ関数 1 / (1 + 25 x^2)（複素平面の x = ±i/5 に極を持つ）."""
    y: Array = 1.0 / (1.0 + 25.0 * x**2)
    return y


def f_abs(x: Array) -> Array:
    """x = 0 で微分できない関数 |x|."""
    y: Array = np.abs(x)
    return y


FUNCTIONS: dict[str, Func] = {"exp(x)": f_exp, "1/(1+25x^2)": f_runge, "|x|": f_abs}


def chebyshev_approx(f: Func, degree: int) -> Chebyshev:
    """チェビシェフ点での補間により、区間 [-1, 1] で f を degree 次のチェビシェフ級数で近似する."""
    return Chebyshev.interpolate(f, degree)


def chebyshev_coefficients(f: Func, kmax: int, degree: int = 1024) -> Array:
    """f のチェビシェフ級数の係数 c_0, ..., c_kmax を求める.

    十分高い次数 degree で補間した係数の先頭を使う。補間の係数には高次の成分が
    折り返して加わる（エイリアシング）が、degree を kmax より十分大きくすればその影響は小さい。
    """
    c: Array = np.asarray(chebyshev_approx(f, degree).coef[: kmax + 1], dtype=np.float64)
    return c


def max_error(p: Chebyshev, f: Func, x: Array) -> float:
    """近似 p と関数 f の最大誤差を返す."""
    return float(np.max(np.abs(p(x) - f(x))))


def main() -> None:
    """係数の減衰、次数ごとの最大誤差、単項式とチェビシェフ多項式の条件数を表示する."""
    x = np.linspace(-1.0, 1.0, 20001)

    print("チェビシェフ係数の絶対値 |c_k|（1024 次の補間の係数から）")
    print(f"{'k':>4s}" + "".join(f" {name:>12s}" for name in FUNCTIONS))
    coefs = {name: chebyshev_coefficients(f, 64) for name, f in FUNCTIONS.items()}
    for k in [0, 2, 4, 8, 16, 32, 64]:
        print(f"{k:4d}" + "".join(f" {abs(coefs[name][k]):12.3e}" for name in FUNCTIONS))

    print()
    print("次数ごとの最大誤差")
    print(f"{'次数':>4s}" + "".join(f" {name:>12s}" for name in FUNCTIONS))
    for degree in [4, 8, 16, 32, 64, 128]:
        errs = [max_error(chebyshev_approx(f, degree), f, x) for f in FUNCTIONS.values()]
        print(f"{degree:4d}" + "".join(f" {e:12.3e}" for e in errs))

    print()
    print("[-1, 1] の 200 点での係数行列の条件数（単項式とチェビシェフ多項式）")
    t = np.linspace(-1.0, 1.0, 200)
    print(f"{'次数':>4s} {'単項式':>10s} {'チェビシェフ':>12s}")
    for degree in [5, 10, 20, 30, 40]:
        cond_mono = np.linalg.cond(np.vander(t, degree + 1, increasing=True))
        cond_cheb = np.linalg.cond(C.chebvander(t, degree))
        print(f"{degree:4d} {cond_mono:10.2e} {cond_cheb:12.2e}")

    # 最小二乗の当てはめも同じ基底で行える（Chebyshev.fit）
    rng = np.random.default_rng(0)
    xs = np.sort(rng.uniform(-1.0, 1.0, 200))
    ys = f_exp(xs) + 1e-3 * rng.standard_normal(xs.size)
    p = Chebyshev.fit(xs, ys, 6)
    print(f"Chebyshev.fit（雑音 1e-3 のデータ、6 次）の最大誤差: {max_error(p, f_exp, x):.3e}")


if __name__ == "__main__":
    main()
