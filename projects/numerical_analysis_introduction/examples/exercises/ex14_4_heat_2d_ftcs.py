"""問 14.4: 2 次元の熱方程式の FTCS で安定条件 r <= 1/4 を実験で確かめる.

u_t = u_xx + u_yy（単位正方形、境界で u = 0）を、両方向とも刻み幅 h の格子と
u^{n+1} = u^n + r (u_E + u_W + u_N + u_S - 4 u^n)（r = dt / h^2）で解く。
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


def ftcs_2d_step(u: Array, r: float) -> Array:
    """2 次元の FTCS（5 点差分）で 1 ステップ進める（境界の値は変えない）.

    Args:
        u: 現在の値（境界を含む 2 次元配列）。
        r: 拡散数 dt / h^2。

    Returns:
        次の時刻の値。
    """
    u_new = u.copy()
    u_new[1:-1, 1:-1] = u[1:-1, 1:-1] + r * (
        u[2:, 1:-1] + u[:-2, 1:-1] + u[1:-1, 2:] + u[1:-1, :-2] - 4.0 * u[1:-1, 1:-1]
    )
    return u_new


def run(n: int, r: float, t_end: float) -> float:
    """山形の初期値から t_end まで計算し、max |u| を返す.

    Args:
        n: 各方向の分割数。
        r: 拡散数。
        t_end: 終了時刻。

    Returns:
        終了時刻での max |u|。
    """
    h = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    xx, yy = np.meshgrid(x, x)
    u = (1.0 - np.abs(2.0 * xx - 1.0)) * (1.0 - np.abs(2.0 * yy - 1.0))  # 角のある初期値
    nsteps = round(t_end / (r * h**2))
    for _ in range(nsteps):
        u = ftcs_2d_step(u, r)
    return float(np.max(np.abs(u)))


def main() -> None:
    """r を変えて t = 0.05 での max |u| を表示する."""
    n, t_end = 32, 0.05
    # 最も振動の激しいモード（市松模様）の増幅率は 1 - 8 r
    print(f"2 次元 FTCS（N = {n}、t = {t_end}）")
    print(f"{'r':>6s} {'1 - 8r':>8s} {'max|u|':>12s}")
    for r in (0.2, 0.25, 0.26, 0.3):
        print(f"{r:6.2f} {1.0 - 8.0 * r:8.2f} {run(n, r, t_end):12.4e}")


if __name__ == "__main__":
    main()
