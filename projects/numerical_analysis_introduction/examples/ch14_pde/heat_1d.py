"""1 次元の熱方程式を陽解法（FTCS）・陰解法・クランク・ニコルソン法で解く.

解く問題は u_t = alpha * u_xx（0 < x < 1）、境界条件 u(0, t) = u(1, t) = 0 である。
格子は x_j = j * dx（j = 0, 1, ..., N）、時刻は t_n = n * dt とし、
拡散数 r = alpha * dt / dx**2 を使って各手法を書く。
"""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.linalg import solve_banded

Array = npt.NDArray[np.float64]


def ftcs_step(u: Array, r: float) -> Array:
    """FTCS（時間に前進差分・空間に中心差分）で 1 ステップ進める.

    Args:
        u: 時刻 t_n の値（両端を含む長さ N + 1 の配列）。両端は境界値として変えない。
        r: 拡散数 alpha * dt / dx**2。

    Returns:
        時刻 t_{n+1} の値（新しい配列）。
    """
    u_new = u.copy()
    # u_j^{n+1} = u_j^n + r (u_{j+1}^n - 2 u_j^n + u_{j-1}^n)
    u_new[1:-1] = u[1:-1] + r * (u[2:] - 2.0 * u[1:-1] + u[:-2])
    return u_new


def heat_ftcs(u0: Array, r: float, nsteps: int) -> Array:
    """FTCS で nsteps ステップ進めた解を返す.

    Args:
        u0: 初期値（両端を含む）。
        r: 拡散数。
        nsteps: ステップ数。

    Returns:
        nsteps ステップ後の値。
    """
    u = u0.copy()
    for _ in range(nsteps):
        u = ftcs_step(u, r)
    return u


def heat_theta(u0: Array, r: float, nsteps: int, theta: float) -> Array:
    """θ 法（theta = 0: FTCS、1: 後退オイラー法、1/2: クランク・ニコルソン法）で解く.

    内部の点について (I - theta r D) u^{n+1} = (I + (1 - theta) r D) u^n を解く。
    D は 3 重対角行列 tridiag(1, -2, 1) で、両端の境界値は 0 とする。

    Args:
        u0: 初期値（両端を含む）。
        r: 拡散数。
        nsteps: ステップ数。
        theta: 陰的に扱う割合（0 以上 1 以下）。

    Returns:
        nsteps ステップ後の値（両端を含む）。
    """
    m = len(u0) - 2  # 内部の点の数
    # 左辺の 3 重対角行列を solve_banded の帯形式（3 行 m 列）で作る
    ab = np.zeros((3, m))
    ab[0, 1:] = -theta * r          # 上の副対角
    ab[1, :] = 1.0 + 2.0 * theta * r  # 対角
    ab[2, :-1] = -theta * r         # 下の副対角
    u = u0.copy()
    for _ in range(nsteps):
        v = u[1:-1]
        # 右辺 (I + (1 - theta) r D) u^n（境界値は 0）
        dv = -2.0 * v
        dv[1:] += v[:-1]
        dv[:-1] += v[1:]
        rhs = v + (1.0 - theta) * r * dv
        u[1:-1] = solve_banded((1, 1), ab, rhs)
    return u


def hat_initial(x: Array) -> Array:
    """三角形（山形）の初期値 u0(x) = 1 - |2x - 1| を返す."""
    return 1.0 - np.abs(2.0 * x - 1.0)


def hat_exact(x: Array, t: float, alpha: float = 1.0, terms: int = 401) -> Array:
    """三角形の初期値に対する厳密解（フーリエ級数）を返す.

    u(x, t) = sum_k b_k exp(-alpha (k pi)^2 t) sin(k pi x)、b_k = 8 sin(k pi / 2) / (k pi)^2。

    Args:
        x: 位置の配列。
        t: 時刻。
        alpha: 熱拡散率。
        terms: 級数の項数。

    Returns:
        u(x, t) の値。
    """
    u = np.zeros_like(x)
    for k in range(1, terms + 1, 2):  # 偶数の k では b_k = 0
        kp = k * np.pi
        u += 8.0 * np.sin(kp / 2.0) / kp**2 * np.exp(-alpha * kp**2 * t) * np.sin(kp * x)
    return u


def heat_errors(n: int, t_end: float, alpha: float = 1.0) -> tuple[float, float, float]:
    """初期値 sin(pi x) で 3 つの手法の t_end での最大誤差を求める.

    FTCS は r = 0.4 程度（t_end を割り切る dt）、後退オイラー法とクランク・ニコルソン法は dt = dx とする。

    Args:
        n: 空間の分割数。
        t_end: 終了時刻。
        alpha: 熱拡散率。

    Returns:
        FTCS、後退オイラー法、クランク・ニコルソン法の最大誤差。
    """
    dx = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    u0 = np.sin(np.pi * x)
    exact = np.exp(-alpha * np.pi**2 * t_end) * u0
    nsteps = int(np.ceil(t_end / (0.4 * dx**2 / alpha)))
    r = alpha * (t_end / nsteps) / dx**2
    e_ftcs = float(np.max(np.abs(heat_ftcs(u0, r, nsteps) - exact)))
    nsteps = round(t_end / dx)
    r = alpha * (t_end / nsteps) / dx**2
    e_be = float(np.max(np.abs(heat_theta(u0, r, nsteps, 1.0) - exact)))
    e_cn = float(np.max(np.abs(heat_theta(u0, r, nsteps, 0.5) - exact)))
    return e_ftcs, e_be, e_cn


def main() -> None:
    """安定条件の確認と、各手法の誤差の比較を表示する."""
    alpha = 1.0
    n = 40
    dx = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    t_end = 0.05

    print("FTCS の安定性（三角形の初期値、N = 40、t = 0.05）")
    print("（steps: ステップ数、max error: 厳密解との差の最大値）")
    print(f"{'r':>6s} {'steps':>8s} {'max|u|':>12s} {'max error':>12s}")
    for r in (0.25, 0.4, 0.5, 0.55):
        dt = r * dx**2 / alpha
        nsteps = round(t_end / dt)
        u = heat_ftcs(hat_initial(x), r, nsteps)
        err = np.max(np.abs(u - hat_exact(x, nsteps * dt, alpha)))
        print(f"{r:6.2f} {nsteps:8d} {np.max(np.abs(u)):12.4e} {err:12.4e}")

    print()
    print("誤差の比較（初期値 sin(pi x)、t = 0.1 での最大誤差）")
    print("FTCS は r = 0.4、後退オイラー法（BE）とクランク・ニコルソン法（CN）は dt = dx")
    print(f"{'N':>5s} {'FTCS':>12s} {'BE':>12s} {'CN':>12s}")
    t_end = 0.1
    for n in (10, 20, 40, 80, 160):
        e_ftcs, e_be, e_cn = heat_errors(n, t_end, alpha)
        print(f"{n:5d} {e_ftcs:12.4e} {e_be:12.4e} {e_cn:12.4e}")


if __name__ == "__main__":
    main()
