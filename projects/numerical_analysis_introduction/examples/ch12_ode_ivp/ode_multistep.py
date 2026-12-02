"""線形多段法（アダムス・バッシュフォース法とアダムス・ムルトン法の予測子・修正子法）で初期値問題を解く."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from ode_runge_kutta import EULER, RHS, RK4, ButcherTableau, Vector, exact_oscillator, f_oscillator, rk_step

# アダムス・バッシュフォース法の係数 beta_j（f_n, f_{n-1}, ... の順）
AB_COEFFS: dict[int, Vector] = {
    1: np.array([1.0]),
    2: np.array([3.0, -1.0]) / 2.0,
    3: np.array([23.0, -16.0, 5.0]) / 12.0,
    4: np.array([55.0, -59.0, 37.0, -9.0]) / 24.0,
}
# 2 段のアダムス・ムルトン法（3 次）の係数（f_{n+1}, f_n, f_{n-1} の順）
AM3_COEFFS = np.array([5.0, 8.0, -1.0]) / 12.0


def adams_bashforth(
    f: RHS, t0: float, t_end: float, y0: Vector, n: int, steps: int, starter: ButcherTableau = RK4
) -> tuple[Vector, Vector]:
    """steps 段のアダムス・バッシュフォース法で解く.

    最初の steps - 1 ステップは 1 段法（starter のルンゲ・クッタ法）で出発値を作る。

    Args:
        f: 右辺の関数 f(t, y)。
        t0: 初期時刻。
        t_end: 終了時刻。
        y0: 初期値（1 次元配列）。
        n: ステップ数。
        steps: 段数（1〜4）。
        starter: 出発値を作るルンゲ・クッタ法のブッチャー表。

    Returns:
        時刻の配列 t と解の配列 Y。
    """
    beta = AB_COEFFS[steps]
    h = (t_end - t0) / n
    t = np.linspace(t0, t_end, n + 1)
    Y = np.empty((n + 1, len(y0)))
    F = np.empty_like(Y)  # 過去の f の値を保存しておく（1 ステップで f の評価は 1 回で済む）
    Y[0] = y0
    for j in range(min(steps - 1, n)):
        Y[j + 1] = rk_step(f, t[j], Y[j], h, starter)
    for j in range(steps):
        F[j] = f(t[j], Y[j])
    for j in range(steps - 1, n):
        # y_{j+1} = y_j + h * (beta_0 f_j + beta_1 f_{j-1} + ...)
        Y[j + 1] = Y[j] + h * (beta @ F[j::-1][:steps])
        F[j + 1] = f(t[j + 1], Y[j + 1])
    return t, Y


def abm3_pece(f: RHS, t0: float, t_end: float, y0: Vector, n: int) -> tuple[Vector, Vector]:
    """3 次のアダムス・バッシュフォース法（予測子）とアダムス・ムルトン法（修正子）の PECE 法で解く.

    Args:
        f: 右辺の関数 f(t, y)。
        t0: 初期時刻。
        t_end: 終了時刻。
        y0: 初期値（1 次元配列）。
        n: ステップ数。

    Returns:
        時刻の配列 t と解の配列 Y。
    """
    h = (t_end - t0) / n
    t = np.linspace(t0, t_end, n + 1)
    Y = np.empty((n + 1, len(y0)))
    F = np.empty_like(Y)
    Y[0] = y0
    for j in range(2):
        Y[j + 1] = rk_step(f, t[j], Y[j], h, RK4)  # 出発値は RK4 で作る
    for j in range(3):
        F[j] = f(t[j], Y[j])
    for j in range(2, n):
        # P（予測）: AB3 で y_{j+1} の予測値を作る
        y_pred = Y[j] + h * (AB_COEFFS[3] @ F[j::-1][:3])
        # E（評価）: 予測値で f を評価する
        f_pred = f(t[j + 1], y_pred)
        # C（修正）: AM3 の右辺の f_{j+1} に予測値での値を代入する
        Y[j + 1] = Y[j] + h * (AM3_COEFFS[0] * f_pred + AM3_COEFFS[1] * F[j] + AM3_COEFFS[2] * F[j - 1])
        # E（評価）: 修正後の値で f を評価して保存する
        F[j + 1] = f(t[j + 1], Y[j + 1])
    return t, Y


def main() -> None:
    """各手法の誤差と観測された収束次数を表示する."""
    print("減衰振動 x'' + 0.2x' + x = 0 を t = 10 まで解いたときの誤差")
    y0 = np.array([1.0, 0.0])
    exact = exact_oscillator(10.0)
    methods: dict[str, Callable[[int], tuple[Vector, Vector]]] = {
        "AB2（出発値 RK4）": lambda n: adams_bashforth(f_oscillator, 0.0, 10.0, y0, n, 2),
        "AB3（出発値 RK4）": lambda n: adams_bashforth(f_oscillator, 0.0, 10.0, y0, n, 3),
        "AB3（出発値オイラー法）": lambda n: adams_bashforth(f_oscillator, 0.0, 10.0, y0, n, 3, EULER),
        "AB3 + AM3（PECE）": lambda n: abm3_pece(f_oscillator, 0.0, 10.0, y0, n),
    }
    for name, solver in methods.items():
        print(f"\n{name}")
        print(f"{'n':>6} {'h':>10} {'誤差':>12} {'観測次数':>8}")
        prev = 0.0
        for n in [50, 100, 200, 400, 800, 1600]:
            _, Y = solver(n)
            err = float(np.linalg.norm(Y[-1] - exact))
            p = f"{np.log2(prev / err):8.3f}" if prev else f"{'-':>8}"
            print(f"{n:6d} {10.0 / n:10.3e} {err:12.4e} {p}")
            prev = err


if __name__ == "__main__":
    main()
