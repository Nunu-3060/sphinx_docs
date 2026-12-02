"""問 14.5: 熱方程式の後退オイラー法とクランク・ニコルソン法の時間方向の収束次数を調べる.

空間の格子を固定し、半離散系（空間だけ離散化した常微分方程式系）の厳密解と比べることで、
時間方向の打ち切り誤差だけを取り出す。初期値 sin(pi x) は差分行列の固有ベクトルなので、
半離散系の厳密解は exp(lambda_1 t) sin(pi x)（lambda_1 は対応する固有値）になる。
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.linalg import solve_banded

Array = npt.NDArray[np.float64]


def theta_scheme(v0: Array, r: float, nsteps: int, theta: float) -> Array:
    """θ 法で内部の節点の値を nsteps ステップ進める（境界値は 0）.

    Args:
        v0: 内部の節点の初期値。
        r: 拡散数 alpha dt / dx^2。
        nsteps: ステップ数。
        theta: 1 なら後退オイラー法、1/2 ならクランク・ニコルソン法。

    Returns:
        nsteps ステップ後の内部の節点の値。
    """
    m = len(v0)
    ab = np.zeros((3, m))
    ab[0, 1:] = -theta * r
    ab[1, :] = 1.0 + 2.0 * theta * r
    ab[2, :-1] = -theta * r
    v = v0.copy()
    for _ in range(nsteps):
        dv = -2.0 * v
        dv[1:] += v[:-1]
        dv[:-1] += v[1:]
        v = solve_banded((1, 1), ab, v + (1.0 - theta) * r * dv)
    return v


def main() -> None:
    """時間刻みを半分にしていったときの誤差と収束次数を表示する."""
    alpha, n, t_end = 1.0, 200, 0.1
    dx = 1.0 / n
    x = np.linspace(dx, 1.0 - dx, n - 1)
    v0 = np.sin(np.pi * x)
    lam = -4.0 * alpha / dx**2 * np.sin(np.pi * dx / 2.0) ** 2  # 絶対値が最小の固有値
    exact = np.exp(lam * t_end) * v0
    print(f"N = {n} に固定、t = {t_end} での最大誤差（半離散系の厳密解との差）")
    print(f"{'steps':>6s} {'dt':>10s} {'BE':>11s} {'order':>6s} {'CN':>11s} {'order':>6s}")
    prev: tuple[float, float] | None = None
    for nsteps in (5, 10, 20, 40, 80, 160):
        dt = t_end / nsteps
        r = alpha * dt / dx**2
        e_be = float(np.max(np.abs(theta_scheme(v0, r, nsteps, 1.0) - exact)))
        e_cn = float(np.max(np.abs(theta_scheme(v0, r, nsteps, 0.5) - exact)))
        if prev is None:
            p_be = p_cn = ""
        else:
            p_be = f"{np.log2(prev[0] / e_be):6.2f}"
            p_cn = f"{np.log2(prev[1] / e_cn):6.2f}"
        print(f"{nsteps:6d} {dt:10.3e} {e_be:11.3e} {p_be:>6s} {e_cn:11.3e} {p_cn:>6s}")
        prev = (e_be, e_cn)


if __name__ == "__main__":
    main()
