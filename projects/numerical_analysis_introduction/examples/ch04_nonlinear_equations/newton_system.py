"""多変数のニュートン法で連立非線形方程式を解く."""

from __future__ import annotations

import math
from collections.abc import Callable

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]


def newton_system(
    F: Callable[[Vector], Vector],
    J: Callable[[Vector], Matrix],
    x0: Vector,
    tol: float = 1e-12,
    max_iter: int = 50,
) -> tuple[Vector, list[Vector]]:
    """多変数のニュートン法で F(x) = 0 の解を求める.

    各反復で連立一次方程式 J(x_k) s = -F(x_k) を解き、x_{k+1} = x_k + s とする。
    ヤコビ行列の逆行列は計算しない。

    Args:
        F: 解を求めるベクトル値関数。
        J: F のヤコビ行列を返す関数。
        x0: 初期値。
        tol: 修正量のノルム ||s|| が tol * max(1, ||x||) 以下になったら停止する。
        max_iter: 反復回数の上限。

    Returns:
        最後の近似値と、初期値を含む近似値の履歴。
    """
    x = np.array(x0, dtype=np.float64)
    history = [x.copy()]
    for _ in range(max_iter):
        s = np.linalg.solve(J(x), -F(x))
        x = x + s
        history.append(x.copy())
        if np.linalg.norm(s) <= tol * max(1.0, float(np.linalg.norm(x))):
            break
    return x, history


def F_example(v: Vector) -> Vector:
    """例題の関数: 円 x^2 + y^2 = 4 と双曲線 xy = 1 の交点."""
    x, y = v
    return np.array([x * x + y * y - 4.0, x * y - 1.0])


def J_example(v: Vector) -> Matrix:
    """例題の関数のヤコビ行列."""
    x, y = v
    return np.array([[2.0 * x, 2.0 * y], [y, x]])


def main() -> None:
    """例題を初期値 (2, 0) から解き、誤差と残差の推移を表示する."""
    # 第 1 象限の厳密解: x^2 = 2 + √3, y = 1 / x
    xe = math.sqrt(2.0 + math.sqrt(3.0))
    exact = np.array([xe, 1.0 / xe])
    sol, history = newton_system(F_example, J_example, np.array([2.0, 0.0]))
    print("円 x^2 + y^2 = 4 と双曲線 xy = 1 の交点（初期値 (2, 0)）")
    print(" k   x_k                 y_k                 ||x_k - x*||   ||F(x_k)||")
    for k, v in enumerate(history):
        err = np.linalg.norm(v - exact)
        res = np.linalg.norm(F_example(v))
        print(f"{k:2d}  {v[0]:.15f}  {v[1]:.15f}  {err:.3e}      {res:.3e}")
    print(f"厳密解: ({exact[0]:.15f}, {exact[1]:.15f})")
    print(f"求めた解: ({sol[0]:.15f}, {sol[1]:.15f})")


if __name__ == "__main__":
    main()
