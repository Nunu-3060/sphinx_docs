"""非線形振り子の周期を数値計算で求め、完全楕円積分による厳密な周期と比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
from scipy.integrate import solve_ivp
from scipy.special import ellipk

FloatArray = npt.NDArray[np.float64]


def pendulum_rhs(t: float, y: FloatArray) -> FloatArray:
    """無次元化した振り子の方程式 θ'' = -sin θ を 1 階化した右辺（y = (θ, ω)）."""
    return np.array([y[1], -np.sin(y[0])])


def period_exact(theta0: float) -> float:
    """振幅 theta0 の振り子の厳密な周期 T = 4 K(m)、m = sin^2(theta0 / 2)（無次元）.

    scipy.special.ellipk の引数はパラメータ m = k^2 である（母数 k ではない）点に注意する。
    """
    return float(4.0 * ellipk(np.sin(0.5 * theta0) ** 2))


def period_numerical(theta0: float, rtol: float = 1e-12) -> float:
    """θ(0) = theta0、ω(0) = 0 から θ = 0 を初めて横切る時刻（周期の 1/4）をイベント検出で求める.

    Args:
        theta0: 振幅（ラジアン、0 < theta0 < π）。
        rtol: solve_ivp の相対許容誤差（絶対許容誤差も同じ値にする）。

    Returns:
        周期（無次元）。
    """

    def crossing(t: float, y: FloatArray) -> float:
        return float(y[0])

    crossing.terminal = True  # type: ignore[attr-defined]
    crossing.direction = -1  # type: ignore[attr-defined]
    sol = solve_ivp(pendulum_rhs, (0.0, 100.0), [theta0, 0.0], method="DOP853",
                    events=crossing, rtol=rtol, atol=rtol)
    return 4.0 * float(sol.t_events[0][0])


def energy(theta: FloatArray, omega: FloatArray) -> FloatArray:
    """無次元のエネルギー ω^2 / 2 - cos θ（位相図の等高線に使う）."""
    return 0.5 * omega**2 - np.cos(theta)


def main() -> None:
    """振幅ごとの周期を表にする."""
    print("非線形振り子の周期（無次元、小振幅の周期 2π = 6.283185）")
    print(f"{'振幅 [度]':>9} {'数値解':>12} {'厳密解 4K(m)':>14} {'相対差':>9} {'T/2π':>8} {'近似 1+θ²/16':>12}")
    for deg in [1, 10, 30, 60, 90, 120, 150, 170, 179]:
        th = np.radians(deg)
        tn = period_numerical(th)
        te = period_exact(th)
        approx = 1.0 + th**2 / 16.0
        print(f"{deg:>9d} {tn:>12.8f} {te:>14.8f} {abs(tn - te) / te:>9.1e} {te / (2 * np.pi):>8.4f} {approx:>12.4f}")


if __name__ == "__main__":
    main()
