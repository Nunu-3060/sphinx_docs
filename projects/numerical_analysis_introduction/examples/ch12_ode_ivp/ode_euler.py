"""オイラー法で初期値問題を解き、局所打ち切り誤差と大域誤差の次数を調べる."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]
RHS = Callable[[float, Vector], Vector]


def euler(f: RHS, t0: float, t_end: float, y0: Vector, n: int) -> tuple[Vector, Vector]:
    """前進オイラー法で y' = f(t, y), y(t0) = y0 を解く.

    Args:
        f: 右辺の関数 f(t, y)。y は 1 次元配列。
        t0: 初期時刻。
        t_end: 終了時刻。
        y0: 初期値（1 次元配列）。
        n: ステップ数（刻み幅は h = (t_end - t0) / n）。

    Returns:
        時刻の配列 t（長さ n + 1）と、解の配列 Y（形状 (n + 1, len(y0))）。
    """
    h = (t_end - t0) / n
    t = np.linspace(t0, t_end, n + 1)
    Y = np.empty((n + 1, len(y0)))
    Y[0] = y0
    for k in range(n):
        # 現在の点での傾き f(t_k, y_k) の方向へ h だけ進む
        Y[k + 1] = Y[k] + h * f(t[k], Y[k])
    return t, Y


def f_test(t: float, y: Vector) -> Vector:
    """試験問題 y' = -2 t y の右辺."""
    return -2.0 * t * y


def exact_test(t: float) -> float:
    """試験問題の厳密解 y(t) = exp(-t^2)（y(0) = 1）."""
    return float(np.exp(-t * t))


def local_error(h: float, t: float = 1.0) -> float:
    """時刻 t の厳密解から 1 ステップだけ進めたときの誤差（局所打ち切り誤差）を返す."""
    y = np.array([exact_test(t)])
    y_next = y + h * f_test(t, y)
    return abs(float(y_next[0]) - exact_test(t + h))


def global_error(n: int, t_end: float = 2.0) -> float:
    """区間 [0, t_end] を n ステップで解いたときの終端での誤差（大域誤差）を返す."""
    _, Y = euler(f_test, 0.0, t_end, np.array([1.0]), n)
    return abs(float(Y[-1, 0]) - exact_test(t_end))


def main() -> None:
    """刻み幅を半分にしながら局所誤差と大域誤差を表示する."""
    print("試験問題 y' = -2ty, y(0) = 1（厳密解 exp(-t^2)）、終端 t = 2")
    print(f"{'n':>6} {'h':>10} {'局所誤差':>12} {'比':>6} {'大域誤差':>12} {'比':>6}")
    prev_loc = prev_glob = 0.0
    for n in [10, 20, 40, 80, 160, 320, 640]:
        h = 2.0 / n
        loc = local_error(h)
        glob = global_error(n)
        r_loc = f"{prev_loc / loc:6.2f}" if prev_loc else f"{'-':>6}"
        r_glob = f"{prev_glob / glob:6.2f}" if prev_glob else f"{'-':>6}"
        print(f"{n:6d} {h:10.3e} {loc:12.4e} {r_loc} {glob:12.4e} {r_glob}")
        prev_loc, prev_glob = loc, glob
    print("比: 1 つ上の行（刻み幅が 2 倍）の誤差との比。局所誤差は約 4（2 次）、大域誤差は約 2（1 次）。")


if __name__ == "__main__":
    main()
