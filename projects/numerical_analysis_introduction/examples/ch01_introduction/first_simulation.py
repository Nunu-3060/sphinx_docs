"""減衰の方程式 dy/dt = -k y をオイラー法で解き、厳密解と比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt


def exact_solution(t: npt.NDArray[np.float64], y0: float, k: float) -> npt.NDArray[np.float64]:
    """減衰の方程式の厳密解 y(t) = y0 exp(-k t) を返す.

    Args:
        t: 時刻の配列。
        y0: 初期値 y(0)。
        k: 減衰の速さを表す正の定数。

    Returns:
        各時刻での厳密解の配列。
    """
    return y0 * np.exp(-k * t)


def euler_decay(y0: float, k: float, t_end: float, n: int) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64]]:
    """減衰の方程式をオイラー法で解く.

    区間 [0, t_end] を n 等分し、刻み幅 h = t_end / n で
    y_{i+1} = y_i + h * (-k y_i) を繰り返す。

    Args:
        y0: 初期値 y(0)。
        k: 減衰の速さを表す正の定数。
        t_end: 終了時刻。
        n: 分割数（ステップ数）。

    Returns:
        (時刻の配列, 数値解の配列)。どちらも長さ n + 1。
    """
    h = t_end / n
    t = np.linspace(0.0, t_end, n + 1)
    y = np.empty(n + 1)
    y[0] = y0
    for i in range(n):
        y[i + 1] = y[i] + h * (-k * y[i])  # 傾き -k y_i で h だけ進む
    return t, y


def main() -> None:
    """分割数を変えてオイラー法の誤差を調べる."""
    y0, k, t_end = 1.0, 1.0, 2.0
    print("y_n: オイラー法の数値解、y(2): 厳密解、error = |y_n - y(2)|")
    print(f"{'n':>6s} {'h':>10s} {'y_n':>14s} {'y(2)':>14s} {'error':>11s} {'ratio':>7s}")
    previous = float("nan")
    for n in [10, 20, 40, 80, 160]:
        t, y = euler_decay(y0, k, t_end, n)
        exact = exact_solution(t, y0, k)
        error = abs(y[-1] - exact[-1])
        # ratio: 刻み幅を半分にしたときに誤差が何分の 1 になったか
        ratio = "-" if np.isnan(previous) else f"{previous / error:.3f}"
        print(f"{n:6d} {t_end / n:10.5f} {y[-1]:14.8f} {exact[-1]:14.8f} {error:11.3e} {ratio:>7s}")
        previous = error


if __name__ == "__main__":
    main()
