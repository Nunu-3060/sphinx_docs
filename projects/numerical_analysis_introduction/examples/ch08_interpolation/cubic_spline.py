"""3 次スプラインを自作し、境界条件ごとに SciPy の CubicSpline と比べる."""

from __future__ import annotations

from typing import Literal

import numpy as np
import numpy.typing as npt
from scipy.interpolate import CubicSpline

Array = npt.NDArray[np.float64]
Boundary = Literal["natural", "clamped", "not-a-knot"]


def solve_tridiagonal(sub: Array, diag: Array, sup: Array, rhs: Array) -> Array:
    """三重対角行列の連立一次方程式をトーマス法で解く（ピボット選択なし、O(n)）.

    i 行目の方程式は sub[i] x[i-1] + diag[i] x[i] + sup[i] x[i+1] = rhs[i]。
    sub[0] と sup[-1] は使わない。

    Args:
        sub: 下側の対角成分。
        diag: 対角成分。
        sup: 上側の対角成分。
        rhs: 右辺。

    Returns:
        解 x の配列。
    """
    n = len(diag)
    c = np.empty(n)
    d = np.empty(n)
    # 前進消去
    c[0] = sup[0] / diag[0]
    d[0] = rhs[0] / diag[0]
    for i in range(1, n):
        m = diag[i] - sub[i] * c[i - 1]
        c[i] = sup[i] / m if i < n - 1 else 0.0
        d[i] = (rhs[i] - sub[i] * d[i - 1]) / m
    # 後退代入
    x = np.empty(n)
    x[-1] = d[-1]
    for i in range(n - 2, -1, -1):
        x[i] = d[i] - c[i] * x[i + 1]
    return x


def spline_moments(
    xn: Array, yn: Array, bc: Boundary = "not-a-knot", slopes: tuple[float, float] = (0.0, 0.0)
) -> Array:
    """3 次スプラインの各節点での 2 階導関数 M_i = S''(x_i) を求める.

    内部の節点 i = 1, ..., n-1 では 1 階導関数の連続性から
    h_{i-1} M_{i-1} + 2 (h_{i-1} + h_i) M_i + h_i M_{i+1} = 6 (d_i - d_{i-1})
    が成り立つ（d_i = (y_{i+1} - y_i) / h_i）。両端の 2 本は境界条件で決める。

    Args:
        xn: 昇順の節点 x_0, ..., x_n。
        yn: 節点での関数値。
        bc: 境界条件。"natural"（自然）、"clamped"（両端の傾きを指定）、"not-a-knot"。
        slopes: bc = "clamped" のときの両端の傾き (S'(x_0), S'(x_n))。

    Returns:
        M_0, ..., M_n の配列。
    """
    h = np.diff(xn)
    d = np.diff(yn) / h
    n = len(h)  # 小区間の数
    # 内部の節点 i = 1, ..., n-1 の方程式
    sub = h[:-1].copy()
    diag = 2.0 * (h[:-1] + h[1:])
    sup = h[1:].copy()
    rhs = 6.0 * (d[1:] - d[:-1])
    M = np.zeros(n + 1)
    if bc == "natural":
        # M_0 = M_n = 0 として内部の n - 1 個を解く
        M[1:-1] = solve_tridiagonal(sub, diag, sup, rhs)
    elif bc == "clamped":
        # 両端の傾きの条件を最初と最後の行に加え、n + 1 個を解く
        s0, sn = slopes
        sub = np.concatenate(([0.0], sub, [h[-1]]))
        diag = np.concatenate(([2.0 * h[0]], diag, [2.0 * h[-1]]))
        sup = np.concatenate(([h[0]], sup, [0.0]))
        rhs = np.concatenate(([6.0 * (d[0] - s0)], rhs, [6.0 * (sn - d[-1])]))
        M[:] = solve_tridiagonal(sub, diag, sup, rhs)
    elif bc == "not-a-knot":
        if n < 3:
            raise ValueError("not-a-knot には 4 個以上の節点が必要である。")
        # x_1 と x_{n-1} で 3 階導関数が連続という条件から M_0, M_n を消去する
        diag[0] = (h[0] + h[1]) * (h[0] + 2.0 * h[1]) / h[1]
        sup[0] = (h[1] ** 2 - h[0] ** 2) / h[1]
        sub[-1] = (h[-2] ** 2 - h[-1] ** 2) / h[-2]
        diag[-1] = (h[-1] + h[-2]) * (h[-1] + 2.0 * h[-2]) / h[-2]
        M[1:-1] = solve_tridiagonal(sub, diag, sup, rhs)
        M[0] = M[1] + h[0] / h[1] * (M[1] - M[2])
        M[-1] = M[-2] + h[-1] / h[-2] * (M[-2] - M[-3])
    else:
        raise ValueError(f"未知の境界条件: {bc}")
    return M


def spline_eval(xn: Array, yn: Array, M: Array, x: Array) -> Array:
    """2 階導関数 M_i からスプラインの値 S(x) を計算する.

    小区間 [x_i, x_{i+1}] では
    S(x) = M_i (x_{i+1} - x)^3 / (6 h_i) + M_{i+1} (x - x_i)^3 / (6 h_i)
         + (y_i / h_i - M_i h_i / 6) (x_{i+1} - x) + (y_{i+1} / h_i - M_{i+1} h_i / 6) (x - x_i)。

    Args:
        xn: 節点。
        yn: 節点での関数値。
        M: spline_moments で求めた 2 階導関数。
        x: 値を求める点の配列。

    Returns:
        S(x) の配列。
    """
    i = np.clip(np.searchsorted(xn, x, side="right") - 1, 0, len(xn) - 2)
    h = xn[i + 1] - xn[i]
    left = xn[i + 1] - x
    right = x - xn[i]
    s: Array = (
        M[i] * left**3 / (6.0 * h)
        + M[i + 1] * right**3 / (6.0 * h)
        + (yn[i] / h - M[i] * h / 6.0) * left
        + (yn[i + 1] / h - M[i + 1] * h / 6.0) * right
    )
    return s


def test_function(x: Array) -> Array:
    """実験に使う関数 f(x) = exp(x) sin(3x)（piecewise_hermite.py と同じ）."""
    y: Array = np.exp(x) * np.sin(3.0 * x)
    return y


def test_slopes(a: float, b: float) -> tuple[float, float]:
    """f(x) = exp(x) sin(3x) の両端での傾き (f'(a), f'(b)) を返す."""
    def df(t: float) -> float:
        return float(np.exp(t) * (np.sin(3.0 * t) + 3.0 * np.cos(3.0 * t)))
    return df(a), df(b)


def main() -> None:
    """SciPy との一致を確かめ、境界条件ごとの誤差の次数を調べる."""
    a, b = 0.0, 2.0
    x = np.linspace(a, b, 20001)
    f = test_function(x)
    slopes = test_slopes(a, b)
    bcs: list[Boundary] = ["natural", "clamped", "not-a-knot"]

    # 節点を不等間隔にして SciPy の CubicSpline と比べる
    rng = np.random.default_rng(0)
    xn = np.sort(np.concatenate(([a, b], rng.uniform(a, b, 9))))
    yn = test_function(xn)
    print("SciPy の CubicSpline との差（不等間隔の 11 点）")
    for bc in bcs:
        M = spline_moments(xn, yn, bc, slopes)
        if bc == "clamped":
            ref = CubicSpline(xn, yn, bc_type=((1, np.array(slopes[0])), (1, np.array(slopes[1]))))
        else:
            ref = CubicSpline(xn, yn, bc_type=bc)
        print(f"  {bc:<11s}: {np.max(np.abs(spline_eval(xn, yn, M, x) - ref(x))):.3e}")

    # 等間隔の節点で区間数を倍々にしたときの最大誤差
    print("f(x) = exp(x) sin(3x) の最大誤差と収束次数（等間隔の節点）")
    print(f"{'区間数':>6s}" + "".join(f" {bc:>11s} {'次数':>5s}" for bc in bcs))
    prev: list[float] = []
    for n in [8, 16, 32, 64, 128, 256]:
        xn = np.linspace(a, b, n + 1)
        yn = test_function(xn)
        errs = [float(np.max(np.abs(spline_eval(xn, yn, spline_moments(xn, yn, bc, slopes), x) - f))) for bc in bcs]
        line = f"{n:6d}"
        for k, e in enumerate(errs):
            order = f"{np.log2(prev[k] / e):5.2f}" if prev else f"{'-':>5s}"
            line += f" {e:11.3e} {order}"
        print(line)
        prev = errs


if __name__ == "__main__":
    main()
