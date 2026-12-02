"""ガウス・ルジャンドル求積の節点と重みを求め、精度を調べる."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from numpy.polynomial import legendre

Array = npt.NDArray[np.float64]
VecFunc = Callable[[Array], Array]


def golub_welsch(n: int) -> tuple[Array, Array]:
    """ゴラブ・ウェルシュ法で n 点のガウス・ルジャンドル公式の節点と重みを求める.

    ルジャンドル多項式の 3 項漸化式の係数から作った対称三重対角行列（ヤコビ行列）の
    固有値が節点、固有ベクトルの第 1 成分の 2 乗の 2 倍が重みになる。

    Args:
        n: 節点の数。

    Returns:
        (節点, 重み) の組（区間 [-1, 1]、節点は昇順）。
    """
    k = np.arange(1, n)
    beta = k / np.sqrt(4.0 * k**2 - 1.0)  # 非対角成分
    jacobi = np.diag(beta, 1) + np.diag(beta, -1)
    nodes, vectors = np.linalg.eigh(jacobi)
    weights = 2.0 * vectors[0, :] ** 2
    return nodes, weights


def gauss_legendre(f: VecFunc, a: float, b: float, n: int) -> float:
    """n 点のガウス・ルジャンドル公式で f の [a, b] での積分を近似する（2n - 1 次まで厳密）.

    Args:
        f: 被積分関数（配列を受け取る）。
        a: 積分区間の左端。
        b: 積分区間の右端。
        n: 節点の数。

    Returns:
        積分の近似値。
    """
    t, w = legendre.leggauss(n)  # [-1, 1] での節点と重み
    x = 0.5 * (b - a) * t + 0.5 * (a + b)  # [a, b] へ 1 次変換する
    return float(0.5 * (b - a) * np.dot(w, f(x)))


def main() -> None:
    """節点と重み、多項式に対する厳密さ、収束の速さを表示する."""
    print("n 点のガウス・ルジャンドル公式の節点と重み（[-1, 1]）")
    for n in (1, 2, 3, 4):
        t, w = legendre.leggauss(n)
        print(f"n = {n}: 節点 " + " ".join(f"{v:+.6f}" for v in t))
        print("       重み " + " ".join(f"{v:+.6f}" for v in w))
    for n in (5, 20, 80):
        t, w = legendre.leggauss(n)
        tg, wg = golub_welsch(n)
        dt, dw = np.max(np.abs(t - tg)), np.max(np.abs(w - wg))
        print(f"n = {n:2d}: leggauss とゴラブ・ウェルシュ法の差  節点 {dt:.1e}  重み {dw:.1e}")
        # 節点はルジャンドル多項式 P_n の根である
        pn = legendre.legval(t, np.eye(n + 1)[n])
        print(f"        max |P_n(節点)| = {np.max(np.abs(pn)):.1e}")

    print()
    n = 3
    print(f"{n} 点の公式で ∫_{{-1}}^{{1}} x^k dx を計算したときの誤差")
    for k in range(2 * n + 2):
        exact = 2.0 / (k + 1) if k % 2 == 0 else 0.0
        approx = gauss_legendre(lambda x: np.asarray(x**k, dtype=np.float64), -1.0, 1.0, n)
        print(f"k = {k}: {abs(approx - exact):.1e}")

    print()

    def runge(x: Array) -> Array:
        return 1.0 / (1.0 + 25.0 * x**2)

    exact_e = math.e - 1.0
    exact_r = 0.4 * math.atan(5.0)
    print(f"{'n':>3} {'e^x on [0,1]':>14} {'1/(1+25x^2) on [-1,1]':>22}")
    for n in (2, 4, 6, 8, 10, 20, 40):
        e1 = abs(gauss_legendre(np.exp, 0.0, 1.0, n) - exact_e)
        e2 = abs(gauss_legendre(runge, -1.0, 1.0, n) - exact_r)
        print(f"{n:3d} {e1:14.1e} {e2:22.1e}")


if __name__ == "__main__":
    main()
