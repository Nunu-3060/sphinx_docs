"""非線形の境界値問題（ブラトゥ問題 u'' + λ e^u = 0）を差分法とニュートン法で解く."""

from __future__ import annotations

import numpy as np
from scipy.optimize import brentq, minimize_scalar

from bvp_finite_difference import Vector, thomas


def bratu_newton(lam: float, n: int, u_init: Vector, tol: float = 1e-12,
                 max_iter: int = 30) -> tuple[Vector, Vector, list[float]]:
    """差分化したブラトゥ問題をニュートン法で解く（u(0) = u(1) = 0、区間を n 等分）.

    Args:
        lam: パラメータ λ。
        n: 区間の分割数。
        u_init: 内部の点 u_1, ..., u_{n-1} の初期値（長さ n - 1）。
        tol: 修正量の最大値ノルムに対する許容誤差。
        max_iter: 最大の反復回数。

    Returns:
        格子点 x（長さ n + 1）、近似解 u（境界の 0 を含む）、反復ごとの残差の最大値ノルムの履歴。
    """
    h = 1.0 / n
    x = np.linspace(0.0, 1.0, n + 1)
    u = np.zeros(n + 1)
    u[1:-1] = u_init
    history: list[float] = []
    for _ in range(max_iter):
        # 残差 G_i = (u_{i-1} - 2 u_i + u_{i+1}) / h^2 + λ exp(u_i)
        G = (u[:-2] - 2.0 * u[1:-1] + u[2:]) / h**2 + lam * np.exp(u[1:-1])
        history.append(float(np.max(np.abs(G))))
        # ヤコビ行列は三重対角: 対角 -2/h^2 + λ exp(u_i)、副対角 1/h^2
        m = n - 1
        a = np.full(m, 1.0 / h**2)
        b = -2.0 / h**2 + lam * np.exp(u[1:-1])
        c = np.full(m, 1.0 / h**2)
        du = thomas(a, b, c, -G)
        u[1:-1] += du
        if not np.all(np.isfinite(u)):
            raise RuntimeError("ニュートン法が発散した。")
        if np.max(np.abs(du)) < tol:
            G = (u[:-2] - 2.0 * u[1:-1] + u[2:]) / h**2 + lam * np.exp(u[1:-1])
            history.append(float(np.max(np.abs(G))))
            return x, u, history
    raise RuntimeError("ニュートン法が収束しなかった。")


def bratu_theta(lam: float, upper: bool) -> float:
    """厳密解のパラメータ θ（θ = sqrt(2λ) cosh(θ/4) の解）を返す（upper なら大きい方）."""
    theta_c = critical_theta()

    def g(th: float) -> float:
        return float(th - np.sqrt(2.0 * lam) * np.cosh(th / 4.0))

    return float(brentq(g, theta_c, 50.0) if upper else brentq(g, 0.0, theta_c))


def critical_theta() -> float:
    """λ(θ) = θ^2 / (2 cosh^2(θ/4)) が最大になる θ（折り返し点）を返す."""
    res = minimize_scalar(lambda th: -th**2 / (2.0 * np.cosh(th / 4.0) ** 2), bounds=(0.1, 10.0),
                          method="bounded", options={"xatol": 1e-12})
    return float(res.x)


def bratu_exact(x: Vector, theta: float) -> Vector:
    """ブラトゥ問題の厳密解 u(x) = -2 ln[cosh((x - 1/2) θ/2) / cosh(θ/4)]."""
    result: Vector = -2.0 * np.log(np.cosh((x - 0.5) * theta / 2.0) / np.cosh(theta / 4.0))
    return result


def main() -> None:
    """λ = 1 の 2 つの解を求め、収束の様子と誤差の次数、解が無くなる λ を表示する."""
    th_c = critical_theta()
    lam_c = th_c**2 / (2.0 * np.cosh(th_c / 4.0) ** 2)
    print(f"解が存在する λ の上限（折り返し点）: λc = {lam_c:.8f}")
    lam, n = 1.0, 40
    xi = np.linspace(0.0, 1.0, n + 1)[1:-1]
    for name, init, upper in [("下側の解（初期値 0）", np.zeros(n - 1), False),
                              ("上側の解（初期値 4 sin(πx)）", 4.0 * np.sin(np.pi * xi), True)]:
        x, u, hist = bratu_newton(lam, n, init)
        print(f"\nλ = {lam}, n = {n}, {name}: 反復ごとの残差の最大値ノルム")
        for k, r in enumerate(hist):
            print(f"  k = {k}: {r:.3e}")
        print(f"  max u = {u.max():.6f}（厳密解 {bratu_exact(np.array([0.5]), bratu_theta(lam, upper))[0]:.6f}）")
    print("\n格子を細かくしたときの誤差（λ = 1）")
    print(f"{'n':>6} {'下側の解の誤差':>14} {'次数':>6} {'上側の解の誤差':>14} {'次数':>6}")
    prev = [0.0, 0.0]
    for n in [10, 20, 40, 80, 160, 320]:
        xi = np.linspace(0.0, 1.0, n + 1)[1:-1]
        cols = []
        for j, (init, upper) in enumerate([(np.zeros(n - 1), False), (4.0 * np.sin(np.pi * xi), True)]):
            x, u, _ = bratu_newton(lam, n, init)
            err = float(np.max(np.abs(u - bratu_exact(x, bratu_theta(lam, upper)))))
            p = f"{np.log2(prev[j] / err):6.2f}" if prev[j] else f"{'-':>6}"
            cols.append(f"{err:14.4e} {p}")
            prev[j] = err
        print(f"{n:6d} " + " ".join(cols))
    print("\nλ = 3.6（> λc）で初期値 0 から反復した場合:")
    try:
        bratu_newton(3.6, 40, np.zeros(39))
    except RuntimeError as error:
        print(f"  {error}")


if __name__ == "__main__":
    main()
