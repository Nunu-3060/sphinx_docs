"""solve_ivp のイベント検出で、空気抵抗のあるボールの最高点と着地の時刻を求める."""

from __future__ import annotations

from typing import Any

import numpy as np
from scipy.integrate import solve_ivp

from ode_runge_kutta import Vector

G = 9.81  # 重力加速度 [m/s^2]
DRAG = 0.02  # 空気抵抗の係数 k [1/m]（加速度 = -k |v| v）


def f_ball(t: float, y: Vector) -> Vector:
    """空気抵抗（速度の 2 乗に比例）のある放物運動の右辺（y = [x, z, vx, vz]）."""
    _, _, vx, vz = y
    speed = np.hypot(vx, vz)
    return np.array([vx, vz, -DRAG * speed * vx, -G - DRAG * speed * vz])


def hit_ground(t: float, y: Vector) -> float:
    """イベント関数: 高さ z。0 になったとき（着地）を検出する."""
    return float(y[1])


def apex(t: float, y: Vector) -> float:
    """イベント関数: 鉛直方向の速度 vz。0 になったとき（最高点）を検出する."""
    return float(y[3])


# イベント関数の属性: terminal なら積分を止める、direction は符号の変わる向き（-1 は正から負）
setattr(hit_ground, "terminal", True)
setattr(hit_ground, "direction", -1)
setattr(apex, "direction", -1)


def throw(speed: float, angle_deg: float) -> Any:
    """初速 speed [m/s]、仰角 angle_deg [度] でボールを投げ、着地まで解く.

    Args:
        speed: 初速の大きさ。
        angle_deg: 仰角（度）。

    Returns:
        solve_ivp の結果（OdeResult）。t_events と y_events にイベントの時刻と状態が入る。
    """
    th = np.deg2rad(angle_deg)
    y0 = [0.0, 0.0, speed * np.cos(th), speed * np.sin(th)]
    return solve_ivp(f_ball, (0.0, 100.0), y0, events=[hit_ground, apex], rtol=1e-9, atol=1e-9, dense_output=True)


def main() -> None:
    """仰角を変えて、最高点・着地の時刻と飛距離を表示する."""
    print(f"初速 30 m/s、空気抵抗の係数 k = {DRAG} 1/m のボール（空気抵抗が無ければ 45 度で最大 {30**2 / G:.2f} m）")
    print(f"{'仰角':>4} {'最高点の時刻':>12} {'最高点の高さ':>12} {'着地の時刻':>10} {'飛距離':>8}")
    for angle in [30.0, 35.0, 40.0, 45.0, 50.0]:
        sol = throw(30.0, angle)
        t_land, y_land = sol.t_events[0][0], sol.y_events[0][0]
        t_top, y_top = sol.t_events[1][0], sol.y_events[1][0]
        print(f"{angle:4.0f} {t_top:12.4f} {y_top[1]:12.4f} {t_land:10.4f} {y_land[0]:8.3f}")
    sol = throw(30.0, 45.0)
    print(f"\n終了の理由: status = {sol.status}（1 は terminal なイベントで停止）, message = {sol.message}")


if __name__ == "__main__":
    main()
