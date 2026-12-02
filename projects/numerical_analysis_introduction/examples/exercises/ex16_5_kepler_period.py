"""問 16.5 の解答: solve_ivp のイベント検出でケプラー問題の周期を測り、2π と比べる."""

from __future__ import annotations

from typing import Literal

import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]
Method = Literal["RK45", "DOP853"]
METHODS: list[Method] = ["RK45", "DOP853"]


def rhs(t: float, y: FloatArray) -> FloatArray:
    """状態 y = (x, y, vx, vy) の時間微分（GM = 1）."""
    r3 = (y[0] ** 2 + y[1] ** 2) ** 1.5
    return np.array([y[2], y[3], -y[0] / r3, -y[1] / r3])


def measure_period(e: float, method: Method, rtol: float) -> tuple[float, int]:
    """近日点から出発し、遠日点（y が正から負へ 0 を横切る点）に達する時刻の 2 倍を周期として返す.

    出発点では y = 0 なので、「負から正へ」の横切りを数えると出発の瞬間を検出してしまう。
    そこで、軌道の対称性から遠日点までの時間が半周期であることを使う。

    Args:
        e: 離心率（軌道長半径 a = 1）。
        method: solve_ivp の手法名。
        rtol: 相対許容誤差（絶対許容誤差は rtol の 1/1000 とする）。

    Returns:
        (測った周期, 右辺の評価回数) の組。
    """

    def cross_down(t: float, y: FloatArray) -> float:
        return float(y[1])

    cross_down.direction = -1  # type: ignore[attr-defined]
    cross_down.terminal = True  # type: ignore[attr-defined]
    y0 = [1.0 - e, 0.0, 0.0, float(np.sqrt((1.0 + e) / (1.0 - e)))]
    sol = solve_ivp(rhs, (0.0, 10.0), y0, method=method, events=cross_down, rtol=rtol, atol=rtol * 1e-3)
    return 2.0 * float(sol.t_events[0][0]), int(sol.nfev)


def main() -> None:
    """離心率・手法・許容誤差を変えて、周期の誤差を表にする."""
    print(f"{'離心率':>6} {'手法':>7} {'rtol':>7} {'周期':>16} {'2π との差':>10} {'評価回数':>8}")
    for e in [0.0, 0.6, 0.9]:
        for method in METHODS:
            for rtol in [1e-4, 1e-8, 1e-12]:
                T, nfev = measure_period(e, method, rtol)
                print(f"{e:>6.1f} {method:>7} {rtol:>7.0e} {T:>16.12f} {T - 2 * np.pi:>10.1e} {nfev:>8d}")


if __name__ == "__main__":
    main()
