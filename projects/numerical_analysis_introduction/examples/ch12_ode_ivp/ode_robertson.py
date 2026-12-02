"""硬い化学反応系（Robertson の問題）を solve_ivp の陽解法と陰解法で解き比べる."""

from __future__ import annotations

import time
from typing import Literal

import numpy as np
from scipy.integrate import solve_ivp

from ode_runge_kutta import Vector

Method = Literal["RK45", "Radau", "BDF", "LSODA"]


def f_robertson(t: float, y: Vector) -> Vector:
    """Robertson の化学反応系の右辺（反応速度定数 0.04, 1e4, 3e7）."""
    y1, y2, y3 = y
    return np.array([
        -0.04 * y1 + 1e4 * y2 * y3,
        0.04 * y1 - 1e4 * y2 * y3 - 3e7 * y2 * y2,
        3e7 * y2 * y2,
    ])


def jac_robertson(t: float, y: Vector) -> Vector:
    """Robertson の問題のヤコビ行列 ∂f/∂y."""
    y1, y2, y3 = y
    return np.array([
        [-0.04, 1e4 * y3, 1e4 * y2],
        [0.04, -1e4 * y3 - 6e7 * y2, -1e4 * y2],
        [0.0, 6e7 * y2, 0.0],
    ])


def main() -> None:
    """各手法のステップ数・関数評価回数と、ヤコビ行列の固有値を表示する."""
    y0 = [1.0, 0.0, 0.0]
    print("Robertson の問題（rtol = 1e-6, atol = 1e-10）")
    print(f"{'T':>6} {'手法':<6} {'ステップ数':>10} {'f の評価':>9} {'LU 分解':>8} {'y1(T)':>12} {'計算時間の目安':>12}")
    for T in [1.0, 10.0, 100.0]:
        methods: list[Method] = ["RK45", "Radau", "BDF", "LSODA"]
        for method in methods:
            start = time.perf_counter()
            sol = solve_ivp(f_robertson, (0.0, T), y0, method=method, rtol=1e-6, atol=1e-10)
            elapsed = time.perf_counter() - start
            # LU 分解の回数は Radau と BDF だけが報告する（RK45 は 0、LSODA は内部で行うが数えない）
            nlu = f"{sol.nlu:8d}" if method in ("Radau", "BDF") else f"{'-':>8}"
            print(f"{T:6.0f} {method:<6} {len(sol.t) - 1:10d} {sol.nfev:9d} {nlu} {sol.y[0, -1]:12.8f} "
                  f"{elapsed:10.2f} 秒")
    # 解がほぼ定常になった後もヤコビ行列には大きな負の固有値が残る（これが硬さの原因）
    sol = solve_ivp(f_robertson, (0.0, 100.0), y0, method="Radau", rtol=1e-8, atol=1e-12)
    lam = np.linalg.eigvals(jac_robertson(100.0, sol.y[:, -1]))
    print("\nt = 100 でのヤコビ行列の固有値:", ", ".join(f"{v.real:.4e}" for v in sorted(lam, key=lambda v: v.real)))
    lam_min = min(v.real for v in lam)
    print(f"陽的ルンゲ・クッタ法の安定条件 h <= 3 / |λ| から見た刻み幅の上限の目安: {3.0 / abs(lam_min):.3e}")


if __name__ == "__main__":
    main()
