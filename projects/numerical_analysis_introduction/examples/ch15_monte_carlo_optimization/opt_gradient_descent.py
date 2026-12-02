"""バックトラッキング直線探索（アルミホ条件）付きの勾配降下法でローゼンブロック関数を最小化する."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

from opt_rosenbrock import X0, X_STAR, rosenbrock, rosenbrock_grad

FloatArray = npt.NDArray[np.float64]


def backtracking(
    f: Callable[[FloatArray], float],
    x: FloatArray,
    fx: float,
    g: FloatArray,
    p: FloatArray,
    alpha0: float = 1.0,
    rho: float = 0.5,
    c1: float = 1e-4,
) -> float:
    """アルミホ条件を満たすまで歩幅を rho 倍に縮める直線探索.

    条件 f(x + α p) <= f(x) + c1 α g・p を満たす最初の α を返す（p は降下方向で g・p < 0）。

    Args:
        f: 目的関数。
        x: 現在の点。
        fx: 現在の点での関数値 f(x)。
        g: 現在の点での勾配。
        p: 探索方向。
        alpha0: 歩幅の初期値。
        rho: 歩幅を縮める倍率（0 < rho < 1）。
        c1: アルミホ条件の定数（0 < c1 < 1）。

    Returns:
        条件を満たす歩幅 α。
    """
    alpha = alpha0
    slope = float(g @ p)  # 方向微分（負）
    while f(x + alpha * p) > fx + c1 * alpha * slope:
        alpha *= rho
        if alpha < 1e-16:
            break
    return alpha


def gradient_descent(
    f: Callable[[FloatArray], float],
    grad: Callable[[FloatArray], FloatArray],
    x0: FloatArray,
    tol: float = 1e-6,
    max_iter: int = 50_000,
) -> tuple[FloatArray, FloatArray]:
    """最急降下方向 -∇f とバックトラッキング直線探索による勾配降下法.

    Args:
        f: 目的関数。
        grad: 勾配を返す関数。
        x0: 初期値。
        tol: 勾配のノルムがこれ以下になったら止める。
        max_iter: 最大反復回数。

    Returns:
        (最終的な点, 各反復の点を並べた配列（形は (反復回数 + 1, 次元）)) の組。
    """
    x = x0.astype(np.float64).copy()
    path = [x.copy()]
    alpha = 1.0
    for _ in range(max_iter):
        g = grad(x)
        if np.linalg.norm(g) <= tol:
            break
        p = -g
        # 前回の歩幅の 2 倍から探索を始める（毎回 1 から縮めるより評価回数が少ない）
        alpha = backtracking(f, x, f(x), g, p, alpha0=min(1.0, 2.0 * alpha))
        x = x + alpha * p
        path.append(x.copy())
    return x, np.array(path)


def main() -> None:
    """初期値 (-1.2, 1) から勾配降下法でローゼンブロック関数を最小化する."""
    x, path = gradient_descent(rosenbrock, rosenbrock_grad, X0)
    n_iter = len(path) - 1
    print(f"勾配降下法: 反復回数 {n_iter}")
    print(f"  解 x = ({x[0]:.8f}, {x[1]:.8f})、最小点との距離 {np.linalg.norm(x - X_STAR):.2e}")
    print(f"{'反復':>6} {'f(x)':>12} {'最小点との距離':>14}")
    for k in [0, 10, 100, 1000, 5000, n_iter]:
        if k <= n_iter:
            xk = path[k]
            print(f"{k:>6d} {rosenbrock(xk):>12.4e} {np.linalg.norm(xk - X_STAR):>14.4e}")


if __name__ == "__main__":
    main()
