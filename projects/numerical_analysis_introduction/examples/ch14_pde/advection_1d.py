"""1 次元の移流方程式を中心差分・風上差分・ラックス・ヴェンドロフ法で解く.

解く問題は u_t + c u_x = 0（0 <= x < 1、周期境界条件、c > 0）である。
格子は x_j = j * dx（j = 0, 1, ..., N - 1）、クーラン数は nu = c * dt / dx とする。
周期境界条件は np.roll で隣の点をずらして表す。
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]
Step = Callable[[Array, float], Array]


def step_ftcs(u: Array, nu: float) -> Array:
    """FTCS（空間に中心差分）で 1 ステップ進める（無条件に不安定）."""
    up = np.roll(u, -1)  # u_{j+1}
    um = np.roll(u, 1)   # u_{j-1}
    return u - 0.5 * nu * (up - um)


def step_upwind(u: Array, nu: float) -> Array:
    """風上差分（c > 0 なので上流側の u_{j-1} を使う）で 1 ステップ進める."""
    um = np.roll(u, 1)
    return u - nu * (u - um)


def step_lax_wendroff(u: Array, nu: float) -> Array:
    """ラックス・ヴェンドロフ法で 1 ステップ進める（時間・空間ともに 2 次精度）."""
    up = np.roll(u, -1)
    um = np.roll(u, 1)
    return u - 0.5 * nu * (up - um) + 0.5 * nu**2 * (up - 2.0 * u + um)


def advect(u0: Array, nu: float, nsteps: int, step: Step) -> Array:
    """スキーム step で nsteps ステップ進めた解を返す.

    Args:
        u0: 初期値（周期的な格子上の N 個の値）。
        nu: クーラン数 c dt / dx。
        nsteps: ステップ数。
        step: 1 ステップ進める関数。

    Returns:
        nsteps ステップ後の値。
    """
    u = u0.copy()
    for _ in range(nsteps):
        u = step(u, nu)
    return u


def square_pulse(x: Array) -> Array:
    """矩形パルス（0.1 <= x <= 0.3 で 1、それ以外で 0）を返す."""
    return np.where((x >= 0.1) & (x <= 0.3), 1.0, 0.0)


def gaussian_pulse(x: Array, center: float = 0.5, width: float = 0.1) -> Array:
    """周期的なガウス型のパルスを返す（中心からの距離は周期 1 で測る）."""
    d = (x - center + 0.5) % 1.0 - 0.5
    return np.exp(-(d / width) ** 2)


def main() -> None:
    """各スキームで 1 周期だけ移流させた結果を比較する."""
    c = 1.0
    schemes: dict[str, Step] = {"FTCS": step_ftcs, "upwind": step_upwind, "LW": step_lax_wendroff}

    print("矩形パルスを 1 周期（t = 1）移流（N = 200、nu = 0.8）")
    n, nu = 200, 0.8
    x = np.arange(n) / n
    nsteps = round(1.0 / (nu / n / c))  # dt = nu dx / c
    u0 = square_pulse(x)
    print("（upwind: 風上差分、LW: ラックス・ヴェンドロフ法、L1 error: 誤差の格子上の平均）")
    print(f"{'scheme':<8s} {'max u':>10s} {'min u':>10s} {'L1 error':>10s}")
    for name, step in schemes.items():
        u = advect(u0, nu, nsteps, step)
        err = np.sum(np.abs(u - u0)) / n
        print(f"{name:<8s} {u.max():10.3e} {u.min():10.3e} {err:10.3e}")

    print()
    print("ガウス型パルスの誤差の収束（t = 1、nu = 0.8、最大誤差）")
    print("（order: 直前の行との誤差の比から求めた収束次数）")
    print(f"{'N':>6s} {'upwind':>10s} {'order':>6s} {'LW':>10s} {'order':>6s}")
    prev: tuple[float, float] | None = None
    for n in (100, 200, 400, 800, 1600):
        x = np.arange(n) / n
        u0 = gaussian_pulse(x)
        nsteps = round(1.0 / (nu / n / c))
        e_up = float(np.max(np.abs(advect(u0, nu, nsteps, step_upwind) - u0)))
        e_lw = float(np.max(np.abs(advect(u0, nu, nsteps, step_lax_wendroff) - u0)))
        if prev is None:
            print(f"{n:6d} {e_up:10.3e} {'':>6s} {e_lw:10.3e} {'':>6s}")
        else:
            p_up = np.log2(prev[0] / e_up)
            p_lw = np.log2(prev[1] / e_lw)
            print(f"{n:6d} {e_up:10.3e} {p_up:6.2f} {e_lw:10.3e} {p_lw:6.2f}")
        prev = (e_up, e_lw)


if __name__ == "__main__":
    main()
