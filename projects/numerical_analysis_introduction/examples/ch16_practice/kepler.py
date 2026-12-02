"""ケプラー問題（惑星軌道）をオイラー法・RK4・Verlet 法で解き、保存量と軌道の誤差を比べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp

FloatArray = npt.NDArray[np.float64]
Stepper = Callable[[FloatArray, float], FloatArray]

# 無次元化した単位系: GM = 1、軌道長半径 a = 1。このとき周期は 2π、エネルギーは -1/2 になる
PERIOD = 2.0 * np.pi
ECC = 0.6  # 離心率


def acceleration(q: FloatArray) -> FloatArray:
    """万有引力による加速度 -q / |q|^3（GM = 1）."""
    r = float(np.hypot(q[0], q[1]))
    return -q / (r * r * r)


def rhs(y: FloatArray) -> FloatArray:
    """状態 y = (x, y, vx, vy) の時間微分."""
    return np.concatenate([y[2:], acceleration(y[:2])])


def euler_step(y: FloatArray, dt: float) -> FloatArray:
    """（陽的）オイラー法の 1 ステップ."""
    return y + dt * rhs(y)


def rk4_step(y: FloatArray, dt: float) -> FloatArray:
    """古典的な 4 次のルンゲ・クッタ法の 1 ステップ."""
    k1 = rhs(y)
    k2 = rhs(y + 0.5 * dt * k1)
    k3 = rhs(y + 0.5 * dt * k2)
    k4 = rhs(y + dt * k3)
    return y + dt / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)


def verlet_step(y: FloatArray, dt: float) -> FloatArray:
    """速度 Verlet 法（シンプレクティック、2 次）の 1 ステップ."""
    q, p = y[:2], y[2:]
    p_half = p + 0.5 * dt * acceleration(q)
    q_new = q + dt * p_half
    p_new = p_half + 0.5 * dt * acceleration(q_new)
    return np.concatenate([q_new, p_new])


STEPPERS: dict[str, Stepper] = {"オイラー法": euler_step, "RK4": rk4_step, "Verlet 法": verlet_step}


def initial_state(e: float = ECC) -> FloatArray:
    """近日点から出発する離心率 e の楕円軌道の初期状態（a = 1、GM = 1）."""
    return np.array([1.0 - e, 0.0, 0.0, np.sqrt((1.0 + e) / (1.0 - e))])


def integrate(step: Stepper, y0: FloatArray, dt: float, n_steps: int) -> FloatArray:
    """固定刻み幅で n_steps ステップ進め、各時刻の状態を返す（形は (n_steps + 1, 4)）."""
    Y = np.empty((n_steps + 1, y0.size))
    Y[0] = y0
    for k in range(n_steps):
        Y[k + 1] = step(Y[k], dt)
    return Y


def energy(Y: FloatArray) -> FloatArray:
    """力学的エネルギー |v|^2 / 2 - 1 / r（各行が状態）."""
    Y = np.atleast_2d(Y)
    return 0.5 * (Y[:, 2] ** 2 + Y[:, 3] ** 2) - 1.0 / np.hypot(Y[:, 0], Y[:, 1])


def angular_momentum(Y: FloatArray) -> FloatArray:
    """角運動量 x vy - y vx（各行が状態）."""
    Y = np.atleast_2d(Y)
    return Y[:, 0] * Y[:, 3] - Y[:, 1] * Y[:, 2]


def perihelion_angle(Y: FloatArray) -> FloatArray:
    """ルンゲ・レンツ・ベクトルの向き（近日点の方向の角度、ラジアン）."""
    Y = np.atleast_2d(Y)
    L = angular_momentum(Y)
    r = np.hypot(Y[:, 0], Y[:, 1])
    ax = Y[:, 3] * L - Y[:, 0] / r
    ay = -Y[:, 2] * L - Y[:, 1] / r
    return np.arctan2(ay, ax)


def reference_solution(y0: FloatArray, t_eval: FloatArray) -> FloatArray:
    """厳しい許容誤差の solve_ivp（DOP853）による参照解（形は (len(t_eval), 4)）."""
    sol = solve_ivp(lambda t, y: rhs(y), (0.0, float(t_eval[-1])), y0, method="DOP853",
                    t_eval=t_eval, rtol=1e-12, atol=1e-12)
    return np.asarray(sol.y.T, dtype=np.float64)


def period_error(step: Stepper, n_per_period: int, n_periods: int = 1) -> float:
    """n_periods 周期後の位置の誤差（厳密解では初期位置に戻る）."""
    y0 = initial_state()
    y = y0.copy()
    dt = PERIOD / n_per_period
    for _ in range(n_per_period * n_periods):
        y = step(y, dt)
    return float(np.hypot(y[0] - y0[0], y[1] - y0[1]))


def main() -> None:
    """保存量の比較、収束試験、刻み幅制御の様子を表示する."""
    y0 = initial_state()
    n_per, n_periods = 500, 10
    dt = PERIOD / n_per
    E0, L0 = energy(y0)[0], angular_momentum(y0)[0]
    print(f"離心率 e = {ECC}、刻み幅 Δt = T/{n_per}、{n_periods} 周期（E0 = {E0:.6f}、L0 = {L0:.6f}）")
    print(f"{'手法':<10} {'エネルギー誤差':>14} {'角運動量誤差':>14} {'近日点の移動 [度]':>16} {'位置の誤差':>11}")
    for name, step in STEPPERS.items():
        Y = integrate(step, y0, dt, n_per * n_periods)
        dE = energy(Y[-1])[0] - E0
        dL = angular_momentum(Y[-1])[0] - L0
        dw = np.degrees(perihelion_angle(Y[-1])[0])
        pos = np.hypot(Y[-1, 0] - y0[0], Y[-1, 1] - y0[1])
        print(f"{name:<10} {dE:>14.3e} {dL:>14.3e} {dw:>16.4f} {pos:>11.3e}")

    # 参照解（solve_ivp）自身の誤差も確かめる
    ref = reference_solution(y0, np.array([0.0, n_periods * PERIOD]))
    print(f"参照解 solve_ivp (DOP853, rtol = atol = 1e-12) の {n_periods} 周期後の位置の誤差: "
          f"{np.hypot(ref[-1, 0] - y0[0], ref[-1, 1] - y0[1]):.2e}")

    print()
    print("収束試験: 1 周期後の位置の誤差")
    ns = [2**k for k in range(8, 15)]
    print(f"{'1 周期のステップ数':>16} " + " ".join(f"{name:>12}" for name in STEPPERS))
    table = {name: [period_error(step, n) for n in ns] for name, step in STEPPERS.items()}
    for i, n in enumerate(ns):
        print(f"{n:>16d} " + " ".join(f"{table[name][i]:>12.3e}" for name in STEPPERS))
    print(f"{'推定した次数':>12} " + " ".join(
        f"{np.log2(table[name][-2] / table[name][-1]):>12.2f}" for name in STEPPERS))

    print()
    print("solve_ivp (RK45) の刻み幅制御: 1 周期")
    for rtol in [1e-6, 1e-9]:
        sol = solve_ivp(lambda t, y: rhs(y), (0.0, PERIOD), y0, method="RK45", rtol=rtol, atol=rtol)
        h = np.diff(sol.t)
        err = np.hypot(sol.y[0, -1] - y0[0], sol.y[1, -1] - y0[1])
        print(f"  rtol = atol = {rtol:.0e}: ステップ数 {h.size:>4d}、刻み幅 最小 {h.min():.2e} 最大 {h.max():.2e}、"
              f"位置の誤差 {err:.2e}")


if __name__ == "__main__":
    main()
