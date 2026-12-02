"""ニュートン法と準ニュートン法（BFGS 法）でローゼンブロック関数を最小化する."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt

from opt_gradient_descent import backtracking
from opt_rosenbrock import X0, X_STAR, rosenbrock, rosenbrock_grad, rosenbrock_hess

FloatArray = npt.NDArray[np.float64]


def newton_minimize(
    f: Callable[[FloatArray], float],
    grad: Callable[[FloatArray], FloatArray],
    hess: Callable[[FloatArray], FloatArray],
    x0: FloatArray,
    tol: float = 1e-10,
    max_iter: int = 200,
) -> tuple[FloatArray, FloatArray]:
    """直線探索付きのニュートン法で f を最小化する.

    ニュートン方向 p = -H^{-1} g が降下方向でない（H が正定値でない）ときは、最急降下方向に切り替える。

    Args:
        f: 目的関数。
        grad: 勾配を返す関数。
        hess: ヘッセ行列を返す関数。
        x0: 初期値。
        tol: 勾配のノルムがこれ以下になったら止める。
        max_iter: 最大反復回数。

    Returns:
        (最終的な点, 各反復の点の配列) の組。
    """
    x = x0.astype(np.float64).copy()
    path = [x.copy()]
    for _ in range(max_iter):
        g = grad(x)
        if np.linalg.norm(g) <= tol:
            break
        p = np.linalg.solve(hess(x), -g)  # H p = -g を解く（逆行列は作らない）
        if g @ p >= 0.0:
            p = -g  # 降下方向でなければ最急降下方向を使う
        alpha = backtracking(f, x, f(x), g, p)
        x = x + alpha * p
        path.append(x.copy())
    return x, np.array(path)


def bfgs(
    f: Callable[[FloatArray], float],
    grad: Callable[[FloatArray], FloatArray],
    x0: FloatArray,
    tol: float = 1e-10,
    max_iter: int = 500,
) -> tuple[FloatArray, FloatArray]:
    """BFGS 法（ヘッセ行列の逆行列の近似 B を更新する準ニュートン法）で f を最小化する.

    Args:
        f: 目的関数。
        grad: 勾配を返す関数。
        x0: 初期値。
        tol: 勾配のノルムがこれ以下になったら止める。
        max_iter: 最大反復回数。

    Returns:
        (最終的な点, 各反復の点の配列) の組。
    """
    x = x0.astype(np.float64).copy()
    n = x.size
    B = np.eye(n)  # 逆ヘッセ行列の近似（単位行列から始める）
    g = grad(x)
    path = [x.copy()]
    for k in range(max_iter):
        if np.linalg.norm(g) <= tol:
            break
        p = -B @ g
        alpha = backtracking(f, x, f(x), g, p)
        s = alpha * p  # 位置の変化
        x_new = x + s
        g_new = grad(x_new)
        y = g_new - g  # 勾配の変化
        sy = float(s @ y)
        if k == 0 and sy > 0.0:
            # 最初の更新の前に B の大きさを関数の曲率に合わせる（よく使われる工夫）
            B = (sy / float(y @ y)) * np.eye(n)
        if sy > 1e-12:
            # BFGS 更新: B ← (I - ρ s y^T) B (I - ρ y s^T) + ρ s s^T、ρ = 1 / (s・y)
            rho = 1.0 / sy
            V = np.eye(n) - rho * np.outer(s, y)
            B = V @ B @ V.T + rho * np.outer(s, s)
        # s・y <= 0 のときは正定値性を保つために更新を飛ばす
        x, g = x_new, g_new
        path.append(x.copy())
    return x, np.array(path)


def main() -> None:
    """初期値 (-1.2, 1) からニュートン法と BFGS 法で最小化し、誤差の推移を表示する."""
    for name, (x, path) in [
        ("ニュートン法", newton_minimize(rosenbrock, rosenbrock_grad, rosenbrock_hess, X0)),
        ("BFGS 法", bfgs(rosenbrock, rosenbrock_grad, X0)),
    ]:
        err = np.linalg.norm(path - X_STAR, axis=1)
        print(f"{name}: 反復回数 {len(path) - 1}、解 ({x[0]:.10f}, {x[1]:.10f})")
        print("  最後の 5 反復の最小点との距離:", " ".join(f"{e:.2e}" for e in err[-5:]))


if __name__ == "__main__":
    main()
