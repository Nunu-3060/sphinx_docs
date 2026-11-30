"""1 次元の進行波を計算し、波の速さを測る。

* Fisher-KPP 方程式: ∂u/∂t = D ∂²u/∂x² + r u (1 - u)
  理論上の速さは 2 √(D r)。
* 双安定な方程式: ∂u/∂t = D ∂²u/∂x² + r u (1 - u) (u - a)
  理論上の速さは √(2 D r) (1/2 - a)（正なら u = 1 の領域が広がる）。
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from laplacian import FloatArray, laplacian_1d


@dataclass
class FrontResult:
    """計算結果。times と positions は波面（u = 0.5 の位置）の時系列。"""

    x: FloatArray
    times: list[float] = field(default_factory=list)
    positions: list[float] = field(default_factory=list)
    profiles: list[FloatArray] = field(default_factory=list)

    def speed(self, skip: float = 0.5) -> float:
        """後半（最初の skip の割合を除いた部分）の位置を直線で近似し、その傾きを速さとする。"""
        t = np.array(self.times)
        p = np.array(self.positions)
        start = int(len(t) * skip)
        slope = np.polyfit(t[start:], p[start:], 1)[0]
        return float(slope)


def front_position(x: FloatArray, u: FloatArray, level: float = 0.5) -> float:
    """u が level を上から下へ横切る位置を、線形補間で求める。"""
    below = np.nonzero(u < level)[0]
    if len(below) == 0 or below[0] == 0:
        return float("nan")
    i = int(below[0])
    # x[i-1] と x[i] の間で u が level になる位置
    ratio = (u[i - 1] - level) / (u[i - 1] - u[i])
    return float(x[i - 1] + ratio * (x[i] - x[i - 1]))


def simulate(diffusivity: float = 1.0, rate: float = 1.0, threshold: float | None = None,
             length: float = 200.0, dx: float = 0.1, t_end: float = 40.0, every: float = 1.0,
             initial_width: float = 10.0) -> FrontResult:
    """左端付近を u = 1 とした初期値から計算する。

    threshold が None なら Fisher-KPP、数値なら双安定な方程式（a = threshold）を解く。
    """
    x = np.arange(0.0, length, dx)
    u = np.where(x < initial_width, 1.0, 0.0)
    dt = 0.4 * dx**2 / diffusivity
    result = FrontResult(x=x)
    steps = int(round(t_end / dt))
    record = max(1, int(round(every / dt)))
    for step in range(steps + 1):
        if step % record == 0:
            result.times.append(step * dt)
            result.positions.append(front_position(x, u))
            result.profiles.append(u.copy())
        if threshold is None:
            reaction = rate * u * (1.0 - u)
        else:
            reaction = rate * u * (1.0 - u) * (u - threshold)
        u = u + dt * (diffusivity * laplacian_1d(u, dx, "neumann") + reaction)
    return result


if __name__ == "__main__":
    print("Fisher-KPP 方程式")
    for d, r in ((1.0, 1.0), (0.5, 1.0), (1.0, 0.5), (2.0, 2.0)):
        speed = simulate(d, r, t_end=60.0, length=300.0).speed()
        print(f"  D = {d}, r = {r}: 測定値 {speed:.3f}、理論値 2 sqrt(Dr) = {2.0 * np.sqrt(d * r):.3f}")
    print("双安定な方程式（D = 1, r = 1）")
    for a in (0.1, 0.3, 0.7):
        result = simulate(1.0, 1.0, threshold=a, length=200.0, t_end=60.0, initial_width=100.0)
        theory = np.sqrt(2.0) * (0.5 - a)
        print(f"  a = {a}: 測定値 {result.speed():.3f}、理論値 {theory:.3f}")
