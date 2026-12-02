"""NumPy・SciPy の数値微分（numpy.gradient と scipy.differentiate.derivative）の使い方を示す."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.differentiate import derivative


def f(x: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
    """要素ごとに計算する関数 sin x（scipy.differentiate.derivative には配列が渡される）."""
    return np.sin(x)


def main() -> None:
    """関数の微分と、格子上のデータの微分の例を表示する."""
    # 関数として与えられている場合: 高次の差分公式と刻み幅の自動調整
    x = np.array([0.0, 1.0, 2.0])
    res = derivative(f, x)
    print("scipy.differentiate.derivative で sin x を微分する")
    for xi, df, err, nfev in zip(x, res.df, res.error, res.nfev):
        print(f"  x = {xi:.1f}: f'(x) = {df:+.15f}  誤差 {abs(df - np.cos(xi)):.1e}"
              f"  誤差の推定値 {err:.1e}  評価回数 {nfev}")

    # 格子上のデータとして与えられている場合: numpy.gradient
    xs = np.linspace(0.0, 1.0, 11)
    ys = xs**3
    exact = 3.0 * xs**2
    for edge_order in (1, 2):
        g = np.gradient(ys, xs, edge_order=edge_order)
        print(f"numpy.gradient（edge_order={edge_order}）で x^3 を微分した誤差: "
              f"内部の点の最大 {np.max(np.abs(g - exact)[1:-1]):.1e}、左端 {abs(g[0] - exact[0]):.1e}、"
              f"右端 {abs(g[-1] - exact[-1]):.1e}")


if __name__ == "__main__":
    main()
