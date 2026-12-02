"""1 次元の波動方程式を陽解法（中心差分、蛙跳び型）で解く.

解く問題は u_tt = c^2 u_xx（0 < x < 1）、両端固定 u(0, t) = u(1, t) = 0、
初期条件 u(x, 0) = f(x)、u_t(x, 0) = 0 である。クーラン数は nu = c * dt / dx とする。
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


def wave_solve(f0: Array, nu: float, nsteps: int, save_every: int = 0) -> tuple[Array, list[Array]]:
    """波動方程式を時間・空間とも中心差分で解く.

    u_j^{n+1} = 2 u_j^n - u_j^{n-1} + nu^2 (u_{j+1}^n - 2 u_j^n + u_{j-1}^n)。
    最初の 1 ステップは初速度 0 とテイラー展開から u^1 = u^0 + (nu^2 / 2) * (中心差分) で求める。

    Args:
        f0: 初期変位（両端を含む長さ N + 1 の配列、両端は 0）。
        nu: クーラン数。
        nsteps: ステップ数。
        save_every: 正の値なら、この間隔ごとの解をリストに保存する（初期値を含む）。

    Returns:
        nsteps ステップ後の解と、保存した解のリスト。
    """
    nu2 = nu**2
    u_old = f0.copy()
    u = f0.copy()
    u[1:-1] = f0[1:-1] + 0.5 * nu2 * (f0[2:] - 2.0 * f0[1:-1] + f0[:-2])
    saved: list[Array] = [f0.copy()] if save_every > 0 else []
    if save_every == 1:
        saved.append(u.copy())
    for n in range(2, nsteps + 1):
        u_new = np.zeros_like(u)
        u_new[1:-1] = 2.0 * u[1:-1] - u_old[1:-1] + nu2 * (u[2:] - 2.0 * u[1:-1] + u[:-2])
        u_old, u = u, u_new
        if save_every > 0 and n % save_every == 0:
            saved.append(u.copy())
    return u, saved


def dalembert_fixed(f: Callable[[Array], Array], x: Array, t: float, c: float = 1.0) -> Array:
    """両端固定・初速度 0 の厳密解（ダランベールの解を鏡像で周期的に拡張したもの）.

    f を x = 0 について奇関数に、周期 2 で拡張した関数 F を使って
    u(x, t) = (F(x - c t) + F(x + c t)) / 2 を返す。

    Args:
        f: [0, 1] 上の初期変位（両端で 0）。
        x: 位置の配列。
        t: 時刻。
        c: 波の速さ。

    Returns:
        u(x, t) の値。
    """
    def extended(s: Array) -> Array:
        s = np.mod(s, 2.0)  # 周期 2 に帰着
        return np.where(s <= 1.0, f(s), -f(2.0 - s))

    return 0.5 * (extended(x - c * t) + extended(x + c * t))


def gaussian(x: Array) -> Array:
    """x = 0.3 を中心とするガウス型の初期変位（両端でほぼ 0）."""
    return np.exp(-(((x - 0.3) / 0.05) ** 2))


def main() -> None:
    """定在波での誤差の収束と、CFL 条件を破ったときの振る舞いを表示する."""
    c = 1.0
    t_end = 0.5
    print("定在波 u = sin(pi x) cos(pi t) の t = 0.5 での最大誤差（nu = 0.5）")
    print(f"{'N':>6s} {'max error':>12s} {'order':>6s}")
    prev = 0.0
    for n in (20, 40, 80, 160, 320):
        x = np.linspace(0.0, 1.0, n + 1)
        nu = 0.5
        nsteps = round(t_end / (nu / n / c))
        u, _ = wave_solve(np.sin(np.pi * x), nu, nsteps)
        err = float(np.max(np.abs(u - np.sin(np.pi * x) * np.cos(np.pi * t_end))))
        order = f"{np.log2(prev / err):6.2f}" if prev > 0 else ""
        print(f"{n:6d} {err:12.4e} {order:>6s}")
        prev = err

    print()
    print("ガウス型の初期変位（N = 200、t = 1）: クーラン数と最大誤差")
    print(f"{'nu':>6s} {'max|u|':>12s} {'max error':>12s}")
    n = 200
    t_end = 1.0
    x = np.linspace(0.0, 1.0, n + 1)
    for nu in (0.5, 0.9, 1.0, 1.02):
        nsteps = round(t_end / (nu / n / c))
        t = nsteps * nu / n / c
        u, _ = wave_solve(gaussian(x), nu, nsteps)
        err = float(np.max(np.abs(u - dalembert_fixed(gaussian, x, t, c))))
        print(f"{nu:6.2f} {np.max(np.abs(u)):12.4e} {err:12.4e}")


if __name__ == "__main__":
    main()
