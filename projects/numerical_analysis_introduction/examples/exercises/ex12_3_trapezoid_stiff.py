"""問 12.3 の解答: 硬い問題で台形則と後退オイラー法を比べ、L 安定性の違いを確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]

LAM = -1000.0  # 速く減衰する成分の固有値


def exact(t: Vector) -> Vector:
    """y' = λ(y - cos t) - sin t, y(0) = 0 の厳密解 y = cos t - exp(λt)."""
    result: Vector = np.cos(t) - np.exp(LAM * t)
    return result


def solve(theta: float, h: float, n: int) -> tuple[Vector, Vector]:
    """θ 法 y_{k+1} = y_k + h[(1-θ) f(t_k, y_k) + θ f(t_{k+1}, y_{k+1})] で解く.

    右辺が y について線形なので、各ステップの方程式は割り算だけで解ける。
    θ = 1 が後退オイラー法、θ = 1/2 が台形則（クランク・ニコルソン法）である。

    Args:
        theta: θ 法のパラメータ。
        h: 刻み幅。
        n: ステップ数。

    Returns:
        時刻の配列と近似解の配列。
    """
    t = h * np.arange(n + 1, dtype=np.float64)
    y = np.zeros(n + 1)
    for k in range(n):
        # f(t, y) = λ y + g(t)、g(t) = -λ cos t - sin t
        g0 = -LAM * np.cos(t[k]) - np.sin(t[k])
        g1 = -LAM * np.cos(t[k + 1]) - np.sin(t[k + 1])
        rhs = y[k] + h * (1.0 - theta) * (LAM * y[k] + g0) + h * theta * g1
        y[k + 1] = rhs / (1.0 - h * theta * LAM)
    return t, y


def main() -> None:
    """h = 0.1 で両方の手法の誤差の推移を表示する."""
    h, n = 0.1, 20
    z = h * LAM
    print(f"h = {h}, z = hλ = {z:.0f}")
    print(f"安定性関数: 後退オイラー法 R(z) = {1.0 / (1.0 - z):.5f}, 台形則 R(z) = {(1.0 + z / 2) / (1.0 - z / 2):.5f}")
    t, y_be = solve(1.0, h, n)
    _, y_tr = solve(0.5, h, n)
    ex = exact(t)
    print(f"{'t':>5} {'後退オイラー法の誤差':>18} {'台形則の誤差':>14}")
    for k in [1, 2, 3, 4, 5, 10, 15, 20]:
        print(f"{t[k]:5.1f} {y_be[k] - ex[k]:18.4e} {y_tr[k] - ex[k]:14.4e}")


if __name__ == "__main__":
    main()
