"""区分線形補間と区分 3 次エルミート補間の誤差の次数を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


def test_function(x: Array) -> Array:
    """実験に使う関数 f(x) = exp(x) sin(3x)."""
    y: Array = np.exp(x) * np.sin(3.0 * x)
    return y


def test_derivative(x: Array) -> Array:
    """f'(x) = exp(x) (sin(3x) + 3 cos(3x))."""
    y: Array = np.exp(x) * (np.sin(3.0 * x) + 3.0 * np.cos(3.0 * x))
    return y


def find_interval(xn: Array, x: Array) -> npt.NDArray[np.intp]:
    """各点 x が属する小区間 [x_i, x_{i+1}] の番号 i を返す（端の点は端の区間に含める）."""
    i = np.searchsorted(xn, x, side="right") - 1
    return np.clip(i, 0, len(xn) - 2)


def piecewise_linear(xn: Array, yn: Array, x: Array) -> Array:
    """区分線形補間（隣り合う節点を直線で結ぶ）.

    Args:
        xn: 昇順の節点の配列。
        yn: 節点での関数値の配列。
        x: 値を求める点の配列。

    Returns:
        補間値の配列（numpy.interp と同じ結果）。
    """
    i = find_interval(xn, x)
    t = (x - xn[i]) / (xn[i + 1] - xn[i])  # 小区間内の位置 0 <= t <= 1
    p: Array = (1.0 - t) * yn[i] + t * yn[i + 1]
    return p


def hermite_cubic(xn: Array, yn: Array, dn: Array, x: Array) -> Array:
    """区分 3 次エルミート補間（各節点で値と傾きの両方を合わせる）.

    小区間 [x_i, x_{i+1}] で t = (x - x_i) / h_i とし、
    p = h00(t) y_i + h10(t) h_i d_i + h01(t) y_{i+1} + h11(t) h_i d_{i+1} とする。

    Args:
        xn: 昇順の節点の配列。
        yn: 節点での関数値の配列。
        dn: 節点での導関数の値の配列。
        x: 値を求める点の配列。

    Returns:
        補間値の配列。
    """
    i = find_interval(xn, x)
    h = xn[i + 1] - xn[i]
    t = (x - xn[i]) / h
    # エルミートの基底関数
    h00 = (1.0 + 2.0 * t) * (1.0 - t) ** 2
    h10 = t * (1.0 - t) ** 2
    h01 = t**2 * (3.0 - 2.0 * t)
    h11 = t**2 * (t - 1.0)
    p: Array = h00 * yn[i] + h10 * h * dn[i] + h01 * yn[i + 1] + h11 * h * dn[i + 1]
    return p


def main() -> None:
    """節点の数を倍々にして最大誤差と収束次数を表示する."""
    a, b = 0.0, 2.0
    x = np.linspace(a, b, 20001)
    f = test_function(x)
    print("f(x) = exp(x) sin(3x) を [0, 2] で補間したときの最大誤差")
    print(f"{'区間数':>6s} {'h':>10s} {'区分線形':>11s} {'次数':>6s} {'エルミート':>11s} {'次数':>6s}")
    prev: tuple[float, float] | None = None
    for n in [8, 16, 32, 64, 128, 256]:
        xn = np.linspace(a, b, n + 1)
        e1 = float(np.max(np.abs(piecewise_linear(xn, test_function(xn), x) - f)))
        e3 = float(np.max(np.abs(hermite_cubic(xn, test_function(xn), test_derivative(xn), x) - f)))
        if prev is None:
            print(f"{n:6d} {(b - a) / n:10.5f} {e1:11.3e} {'-':>6s} {e3:11.3e} {'-':>6s}")
        else:
            p1, p3 = np.log2(prev[0] / e1), np.log2(prev[1] / e3)
            print(f"{n:6d} {(b - a) / n:10.5f} {e1:11.3e} {p1:6.2f} {e3:11.3e} {p3:6.2f}")
        prev = (e1, e3)
    xn = np.linspace(a, b, 9)
    diff = np.max(np.abs(piecewise_linear(xn, test_function(xn), x) - np.interp(x, xn, test_function(xn))))
    print(f"numpy.interp との差: {diff:.3e}")


if __name__ == "__main__":
    main()
