"""問 1.3 の解答: 減衰の方程式をオイラー法とホイン法で解き、誤差の減り方を比べる."""

from __future__ import annotations

import math


def euler_final(k: float, y0: float, t_end: float, n: int) -> float:
    """オイラー法で dy/dt = -k y を解き、時刻 t_end での値を返す.

    Args:
        k: 減衰の速さを表す正の定数。
        y0: 初期値。
        t_end: 終了時刻。
        n: ステップ数。

    Returns:
        時刻 t_end での数値解。
    """
    h = t_end / n
    y = y0
    for _ in range(n):
        y = y + h * (-k * y)
    return y


def heun_final(k: float, y0: float, t_end: float, n: int) -> float:
    """ホイン法（2 次のルンゲ・クッタ法）で dy/dt = -k y を解き、時刻 t_end での値を返す.

    オイラー法で仮に進めた点の傾きと、出発点の傾きの平均で進む。

    Args:
        k: 減衰の速さを表す正の定数。
        y0: 初期値。
        t_end: 終了時刻。
        n: ステップ数。

    Returns:
        時刻 t_end での数値解。
    """
    h = t_end / n
    y = y0
    for _ in range(n):
        s1 = -k * y  # 出発点の傾き
        s2 = -k * (y + h * s1)  # オイラー法で仮に進めた点の傾き
        y = y + h * (s1 + s2) / 2
    return y


def main() -> None:
    """ステップ数を 2 倍ずつ増やして、両方法の誤差と誤差の比を表示する."""
    k, y0, t_end = 1.0, 1.0, 2.0
    exact = y0 * math.exp(-k * t_end)
    print(f"{'n':>5s} {'error(Euler)':>13s} {'ratio':>7s} {'error(Heun)':>13s} {'ratio':>7s}")
    prev_e = prev_h = 0.0
    for n in [10, 20, 40, 80, 160]:
        e_euler = abs(euler_final(k, y0, t_end, n) - exact)
        e_heun = abs(heun_final(k, y0, t_end, n) - exact)
        r_e = f"{prev_e / e_euler:7.3f}" if prev_e else f"{'-':>7s}"
        r_h = f"{prev_h / e_heun:7.3f}" if prev_h else f"{'-':>7s}"
        print(f"{n:5d} {e_euler:13.3e} {r_e} {e_heun:13.3e} {r_h}")
        prev_e, prev_h = e_euler, e_heun


if __name__ == "__main__":
    main()
