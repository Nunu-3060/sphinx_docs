"""拡散方程式 ∂c/∂t = D ∂²c/∂x² を差分法で解き、解析解と比べる。

実行すると、次の 2 つを表示する。

1. 安定条件を満たすとき、数値解が解析解（ガウス関数）とよく一致すること。
2. 安定条件を破ると（r = D dt / dx² > 1/2）、数値解が発散すること。
"""

from __future__ import annotations

import numpy as np

from laplacian import Boundary, FloatArray, laplacian_1d


def gaussian(x: FloatArray, t: float, diffusivity: float, mass: float = 1.0) -> FloatArray:
    """原点に置いた量 mass が時間 t だけ拡散したときの濃度（解析解）。"""
    result: FloatArray = mass / np.sqrt(4.0 * np.pi * diffusivity * t) * np.exp(-(x**2) / (4.0 * diffusivity * t))
    return result


def simulate(c0: FloatArray, diffusivity: float, dx: float, dt: float, steps: int,
             boundary: Boundary = "neumann") -> FloatArray:
    """陽的オイラー法で steps ステップ進めた濃度を返す。"""
    c = c0.copy()
    for _ in range(steps):
        c += dt * diffusivity * laplacian_1d(c, dx, boundary)
    return c


def compare_with_exact(n: int, r: float, t0: float = 1.0, t1: float = 5.0, diffusivity: float = 1.0) -> float:
    """時刻 t0 の解析解から始めて t1 まで計算し、解析解との最大誤差を返す。

    r = D dt / dx² を固定して格子を細かくすると、誤差は dx² に比例して小さくなる。
    """
    length = 40.0
    dx = length / n
    x = (np.arange(n) + 0.5) * dx - length / 2.0
    dt = r * dx**2 / diffusivity
    steps = int(round((t1 - t0) / dt))
    c = simulate(gaussian(x, t0, diffusivity), diffusivity, dx, dt, steps)
    exact = gaussian(x, t0 + steps * dt, diffusivity)
    return float(np.max(np.abs(c - exact)))


if __name__ == "__main__":
    print("安定条件を満たす場合（r = 0.4）: 格子を細かくしたときの誤差")
    for n in (100, 200, 400, 800):
        print(f"  格子点 {n:4d}: 最大誤差 {compare_with_exact(n, 0.4):.3e}")

    print("安定条件を破る場合（r = 0.6）")
    n = 200
    x = np.linspace(-20.0, 20.0, n)
    c = gaussian(x, 1.0, 1.0)
    dx = x[1] - x[0]
    for steps in (0, 100, 200, 300):
        result = simulate(c, 1.0, dx, 0.6 * dx**2, steps)
        print(f"  {steps:3d} ステップ後の最大値: {np.max(np.abs(result)):.3e}")
