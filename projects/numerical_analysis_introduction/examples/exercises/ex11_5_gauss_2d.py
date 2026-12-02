"""問 11.5: テンソル積のガウス・ルジャンドル公式で 2 重積分を計算し、dblquad と比べる."""

from __future__ import annotations

import math

import numpy as np
from numpy.polynomial import legendre
from scipy import integrate
from scipy.special import expi


def gauss_2d_exp_xy(n: int) -> float:
    """∫_0^1 ∫_0^1 exp(xy) dx dy を各軸 n 点（合計 n^2 点）のガウス・ルジャンドル公式で計算する."""
    t, w = legendre.leggauss(n)
    x, wx = 0.5 * (t + 1.0), 0.5 * w  # [0, 1] へ変換
    X, Y = np.meshgrid(x, x, indexing="ij")
    W = np.outer(wx, wx)  # 2 次元の重みは 1 次元の重みの積
    return float(np.sum(W * np.exp(X * Y)))


def main() -> None:
    """節点の数を増やしたときの誤差と、dblquad の結果を表示する."""
    # 厳密値: ∫_0^1 (e^y - 1)/y dy = Ei(1) - γ（γ はオイラーの定数）
    exact = float(expi(1.0)) - float(np.euler_gamma)
    print(f"厳密値 {exact:.16f}")
    print(f"{'n':>3} {'評価回数':>8} {'誤差':>10}")
    for n in range(1, 9):
        print(f"{n:3d} {n * n:8d} {abs(gauss_2d_exp_xy(n) - exact):10.1e}")

    def func(y: float, x: float) -> float:
        return math.exp(x * y)

    value, err_est = integrate.dblquad(func, 0.0, 1.0, 0.0, 1.0)
    print(f"dblquad: 誤差 {abs(value - exact):.1e}（推定値 {err_est:.1e}）")


if __name__ == "__main__":
    main()
