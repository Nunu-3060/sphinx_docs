"""問 12.5 の解答: solve_ivp のイベント検出で、跳ね返るボールの衝突時刻を求める."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

Vector = npt.NDArray[np.float64]

G = 9.81  # 重力加速度 [m/s^2]
E = 0.8  # 反発係数


def f(t: float, y: Vector) -> Vector:
    """自由落下 z'' = -g の右辺（y = [z, v]）."""
    return np.array([y[1], -G])


def ground(t: float, y: Vector) -> float:
    """イベント関数: 高さ z が 0 になったら止める."""
    return float(y[0])


setattr(ground, "terminal", True)
setattr(ground, "direction", -1)


def bounce_times(z0: float, v0: float, n_bounce: int) -> list[float]:
    """衝突のたびに速度を -E 倍して積分をやり直し、衝突時刻の列を返す.

    Args:
        z0: 初期の高さ。
        v0: 初期の速度（上向きが正）。
        n_bounce: 求める衝突の回数。

    Returns:
        衝突時刻のリスト。
    """
    t0, y0 = 0.0, np.array([z0, v0])
    times = []
    for _ in range(n_bounce):
        sol = solve_ivp(f, (t0, t0 + 100.0), y0, events=ground, rtol=1e-10, atol=1e-12)
        t_hit = float(sol.t_events[0][0])
        v_hit = float(sol.y_events[0][0][1])
        times.append(t_hit)
        # 地面で跳ね返す: 位置は 0、速度は -E 倍（次の積分の初期値）
        t0, y0 = t_hit, np.array([0.0, -E * v_hit])
    return times


def main() -> None:
    """数値的に求めた衝突時刻を、解析的な値と比べる."""
    v0 = 10.0
    times = bounce_times(0.0, v0, 6)
    # 解析解: 1 回目は 2 v0 / g、以降は滞空時間が E 倍ずつになる
    exact, t, tau = [], 0.0, 2.0 * v0 / G
    for _ in range(6):
        t += tau
        exact.append(t)
        tau *= E
    print(f"初速 {v0} m/s で真上に投げ、反発係数 {E} で跳ね返るボール")
    print(f"{'回':>3} {'数値解':>12} {'解析解':>12} {'差':>10}")
    for k, (tn, te) in enumerate(zip(times, exact), start=1):
        print(f"{k:3d} {tn:12.8f} {te:12.8f} {abs(tn - te):10.2e}")
    print(f"無限回の衝突が終わる時刻（解析解）: {2.0 * v0 / G / (1.0 - E):.6f} 秒")


if __name__ == "__main__":
    main()
