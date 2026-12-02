"""ブッチャー表で与えた陽的ルンゲ・クッタ法で初期値問題を解き、収束次数を確かめる."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]
RHS = Callable[[float, Vector], Vector]


@dataclass(frozen=True)
class ButcherTableau:
    """陽的ルンゲ・クッタ法のブッチャー表.

    Attributes:
        name: 手法の名前。
        A: 係数行列 a_ij（狭義下三角行列）。
        b: 重み b_i。
        c: 節点 c_i（c_i = a_i1 + ... + a_i,i-1）。
        order: 手法の次数。
    """

    name: str
    A: Vector
    b: Vector
    c: Vector
    order: int


EULER = ButcherTableau("オイラー法", np.array([[0.0]]), np.array([1.0]), np.array([0.0]), 1)
HEUN = ButcherTableau(
    "ホイン法",
    np.array([[0.0, 0.0], [1.0, 0.0]]),
    np.array([0.5, 0.5]),
    np.array([0.0, 1.0]),
    2,
)
MIDPOINT = ButcherTableau(
    "中点法",
    np.array([[0.0, 0.0], [0.5, 0.0]]),
    np.array([0.0, 1.0]),
    np.array([0.0, 0.5]),
    2,
)
RK4 = ButcherTableau(
    "古典的 RK4",
    np.array([[0.0, 0.0, 0.0, 0.0], [0.5, 0.0, 0.0, 0.0], [0.0, 0.5, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0]]),
    np.array([1.0, 2.0, 2.0, 1.0]) / 6.0,
    np.array([0.0, 0.5, 0.5, 1.0]),
    4,
)


def rk_step(f: RHS, t: float, y: Vector, h: float, tab: ButcherTableau) -> Vector:
    """陽的ルンゲ・クッタ法で 1 ステップ進める.

    Args:
        f: 右辺の関数 f(t, y)。
        t: 現在の時刻。
        y: 現在の値。
        h: 刻み幅。
        tab: ブッチャー表。

    Returns:
        時刻 t + h での近似値。
    """
    s = len(tab.b)
    k = np.zeros((s, len(y)))
    for i in range(s):
        # 段 i の値 Y_i = y + h * sum_j a_ij k_j（j < i だけを使うので陽的に計算できる）
        Yi = y + h * (tab.A[i, :i] @ k[:i])
        k[i] = f(t + tab.c[i] * h, Yi)
    result: Vector = y + h * (tab.b @ k)
    return result


def rk_solve(f: RHS, t0: float, t_end: float, y0: Vector, n: int, tab: ButcherTableau) -> tuple[Vector, Vector]:
    """固定刻み幅のルンゲ・クッタ法で初期値問題を解く.

    Args:
        f: 右辺の関数 f(t, y)。
        t0: 初期時刻。
        t_end: 終了時刻。
        y0: 初期値（1 次元配列）。
        n: ステップ数。
        tab: ブッチャー表。

    Returns:
        時刻の配列 t（長さ n + 1）と解の配列 Y（形状 (n + 1, len(y0))）。
    """
    h = (t_end - t0) / n
    t = np.linspace(t0, t_end, n + 1)
    Y = np.empty((n + 1, len(y0)))
    Y[0] = y0
    for j in range(n):
        Y[j + 1] = rk_step(f, t[j], Y[j], h, tab)
    return t, Y


def f_oscillator(t: float, y: Vector) -> Vector:
    """減衰振動 x'' + 0.2 x' + x = 0 を 1 階化した右辺（y = [x, v]）."""
    x, v = y
    return np.array([v, -x - 0.2 * v])


def exact_oscillator(t: float) -> Vector:
    """減衰振動の厳密解（x(0) = 1, v(0) = 0）."""
    zeta, w = 0.1, np.sqrt(1.0 - 0.01)
    x = np.exp(-zeta * t) * (np.cos(w * t) + zeta / w * np.sin(w * t))
    v = -np.exp(-zeta * t) * (1.0 / w) * np.sin(w * t)
    return np.array([x, v])


def oscillator_error(n: int, tab: ButcherTableau, t_end: float = 10.0) -> float:
    """減衰振動を n ステップで解き、終端での誤差（2 ノルム）を返す."""
    _, Y = rk_solve(f_oscillator, 0.0, t_end, np.array([1.0, 0.0]), n, tab)
    return float(np.linalg.norm(Y[-1] - exact_oscillator(t_end)))


def main() -> None:
    """各手法の誤差と観測された収束次数を表示する."""
    print("減衰振動 x'' + 0.2x' + x = 0, x(0) = 1, x'(0) = 0 を t = 10 まで解いたときの誤差")
    ns = [25, 50, 100, 200, 400, 800]
    for tab in [EULER, HEUN, MIDPOINT, RK4]:
        print(f"\n{tab.name}（理論上の次数 {tab.order}、1 ステップあたり f の評価 {len(tab.b)} 回）")
        print(f"{'n':>6} {'h':>10} {'誤差':>12} {'観測次数':>8}")
        prev = 0.0
        for n in ns:
            err = oscillator_error(n, tab)
            p = f"{np.log2(prev / err):8.3f}" if prev else f"{'-':>8}"
            print(f"{n:6d} {10.0 / n:10.3e} {err:12.4e} {p}")
            prev = err


if __name__ == "__main__":
    main()
