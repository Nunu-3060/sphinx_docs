"""SciPy の 1 次元補間（CubicSpline・PCHIP・Akima など）を段差のあるデータで比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.interpolate import (
    Akima1DInterpolator,
    BarycentricInterpolator,
    CubicSpline,
    PchipInterpolator,
    make_interp_spline,
)

Array = npt.NDArray[np.float64]


def step_data() -> tuple[Array, Array]:
    """段差のある単調なデータ（0 から 1 に急に上がる）を返す."""
    xn = np.arange(0.0, 11.0)
    yn = np.where(xn < 5.0, 0.0, 1.0)
    yn[5] = 0.5
    return xn, yn


def interpolants(xn: Array, yn: Array) -> dict[str, Array]:
    """各手法で細かい点での補間値を求める.

    Args:
        xn: 節点。
        yn: 節点での値。

    Returns:
        {手法の名前: 補間値の配列}（評価点は linspace(x_0, x_n, 2001)）。
    """
    x = np.linspace(xn[0], xn[-1], 2001)
    return {
        "numpy.interp": np.interp(x, xn, yn),
        "CubicSpline": CubicSpline(xn, yn)(x),
        "PchipInterpolator": PchipInterpolator(xn, yn)(x),
        "Akima1DInterpolator": Akima1DInterpolator(xn, yn)(x),
        "Barycentric (10 次)": BarycentricInterpolator(xn, yn)(x),
    }


def main() -> None:
    """データの範囲 [0, 1] からのはみ出し（オーバーシュート）を比べる."""
    xn, yn = step_data()
    print("段差のあるデータ（値は 0 から 1）の補間値の範囲")
    print(f"{'手法':<22s} {'最小値':>10s} {'最大値':>10s}")
    for name, p in interpolants(xn, yn).items():
        print(f"{name:<22s} {p.min():10.4f} {p.max():10.4f}")

    # make_interp_spline(k=3) の既定は CubicSpline と同じ not-a-knot のスプライン
    x = np.linspace(0.0, 10.0, 2001)
    diff = np.max(np.abs(make_interp_spline(xn, yn, k=3)(x) - CubicSpline(xn, yn)(x)))
    print(f"make_interp_spline(k=3) と CubicSpline の差: {diff:.3e}")


if __name__ == "__main__":
    main()
