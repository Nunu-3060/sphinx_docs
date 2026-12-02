"""ラグランジュ補間を素朴な形と重心形式で計算し、SciPy の結果と比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.interpolate import BarycentricInterpolator

Array = npt.NDArray[np.float64]


def lagrange_basis(xn: Array, k: int, x: Array) -> Array:
    """ラグランジュの基底多項式 ell_k(x) の値を返す.

    ell_k(x) = prod_{j != k} (x - x_j) / (x_k - x_j)

    Args:
        xn: 節点 x_0, ..., x_n（互いに異なる）。
        k: 基底の番号（0 <= k <= n）。
        x: 値を求める点の配列。

    Returns:
        ell_k(x) の配列。
    """
    value = np.ones_like(x)
    for j in range(len(xn)):
        if j != k:
            value *= (x - xn[j]) / (xn[k] - xn[j])
    return value


def lagrange_eval(xn: Array, yn: Array, x: Array) -> Array:
    """ラグランジュ補間多項式 p(x) = sum_k y_k ell_k(x) を素朴に計算する.

    1 点あたり O(n^2) の計算量がかかる。理解のための実装である。

    Args:
        xn: 節点の配列。
        yn: 節点での関数値の配列。
        x: 値を求める点の配列。

    Returns:
        p(x) の配列。
    """
    p = np.zeros_like(x)
    for k in range(len(xn)):
        p += yn[k] * lagrange_basis(xn, k, x)
    return p


def barycentric_weights(xn: Array) -> Array:
    """重心形式の重み w_k = 1 / prod_{j != k} (x_k - x_j) を計算する（O(n^2)）.

    Args:
        xn: 節点の配列。

    Returns:
        重み w_0, ..., w_n の配列。
    """
    diff = xn[:, None] - xn[None, :]  # diff[k, j] = x_k - x_j
    np.fill_diagonal(diff, 1.0)  # j = k の項は積から除く
    w: Array = 1.0 / np.prod(diff, axis=1)
    return w


def barycentric_eval(xn: Array, yn: Array, w: Array, x: Array) -> Array:
    """重心形式（第 2 形式）で補間多項式の値を計算する（1 点あたり O(n)）.

    p(x) = sum_k (w_k / (x - x_k)) y_k / sum_k (w_k / (x - x_k))

    Args:
        xn: 節点の配列。
        yn: 節点での関数値の配列。
        w: barycentric_weights で求めた重み。
        x: 値を求める点の配列。

    Returns:
        p(x) の配列。
    """
    diff = x[:, None] - xn[None, :]
    exact = diff == 0.0  # 節点と一致する点では 0 除算になるので別に扱う
    diff[exact] = 1.0
    c = w[None, :] / diff
    p: Array = (c @ yn) / np.sum(c, axis=1)
    rows, cols = np.nonzero(exact)
    p[rows] = yn[cols]  # 節点では y_k をそのまま返す
    return p


def chebyshev_nodes(n: int, a: float = -1.0, b: float = 1.0) -> Array:
    """区間 [a, b] のチェビシェフ点（T_{n+1} の零点）n + 1 個を返す.

    Args:
        n: 補間多項式の次数（節点は n + 1 個）。
        a: 区間の左端。
        b: 区間の右端。

    Returns:
        昇順に並べた節点の配列。
    """
    k = np.arange(n + 1)
    t = np.cos((2 * k + 1) * np.pi / (2 * (n + 1)))[::-1]  # [-1, 1] の点
    x: Array = 0.5 * (a + b) + 0.5 * (b - a) * t
    return x


def main() -> None:
    """sin(x) の補間で、素朴な形・重心形式・SciPy の結果を比べる."""
    xn = np.linspace(0.0, np.pi, 6)  # 5 次の補間（節点 6 個）
    yn = np.sin(xn)
    x = np.linspace(0.0, np.pi, 1001)

    p_naive = lagrange_eval(xn, yn, x)
    w = barycentric_weights(xn)
    p_bary = barycentric_eval(xn, yn, w, x)
    p_scipy = BarycentricInterpolator(xn, yn)(x)

    print("sin(x) を [0, pi] の等間隔の 6 点で補間（5 次）")
    print(f"重心形式の重み w_k: {np.array2string(w, precision=4)}")
    print(f"最大誤差 |p - sin|            : {np.max(np.abs(p_bary - np.sin(x))):.3e}")
    print(f"素朴な形と重心形式の差        : {np.max(np.abs(p_naive - p_bary)):.3e}")
    print(f"重心形式と SciPy の差         : {np.max(np.abs(p_scipy - p_bary)):.3e}")
    print(f"節点での値の誤差（重心形式）  : {np.max(np.abs(barycentric_eval(xn, yn, w, xn) - yn)):.3e}")


if __name__ == "__main__":
    main()
