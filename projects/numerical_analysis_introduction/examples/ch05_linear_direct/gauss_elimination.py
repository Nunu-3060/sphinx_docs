"""ガウスの消去法と後退代入で連立一次方程式を解き、ピボット選択の有無を比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]


def back_substitution(U: Matrix, y: Vector) -> Vector:
    """上三角行列 U について U x = y を後退代入で解く.

    Args:
        U: 対角成分が 0 でない上三角行列（n x n）。
        y: 右辺のベクトル（長さ n）。

    Returns:
        解 x。
    """
    n = len(y)
    x = np.zeros(n)
    for i in range(n - 1, -1, -1):
        # x_i = (y_i - Σ_{j>i} u_ij x_j) / u_ii
        x[i] = (y[i] - U[i, i + 1:] @ x[i + 1:]) / U[i, i]
    return x


def gauss_elimination(A: Matrix, b: Vector, pivoting: bool = True) -> Vector:
    """ガウスの消去法（前進消去 + 後退代入）で A x = b を解く.

    Args:
        A: 係数行列（n x n）。書き換えないようにコピーして使う。
        b: 右辺のベクトル（長さ n）。
        pivoting: True なら部分ピボット選択を行う。

    Returns:
        解 x。

    Raises:
        ZeroDivisionError: ピボットが 0 になった場合。
    """
    U = np.array(A, dtype=np.float64)
    y = np.array(b, dtype=np.float64)
    n = len(y)
    for k in range(n - 1):
        if pivoting:
            # 第 k 列の k 行目以下で絶対値が最大の行を k 行目と入れ替える
            p = k + int(np.argmax(np.abs(U[k:, k])))
            if p != k:
                U[[k, p], :] = U[[p, k], :]
                y[[k, p]] = y[[p, k]]
        if U[k, k] == 0.0:
            raise ZeroDivisionError(f"第 {k} 段のピボットが 0 になった。")
        for i in range(k + 1, n):
            m = U[i, k] / U[k, k]  # 乗数
            U[i, k:] -= m * U[k, k:]
            y[i] -= m * y[k]
    return back_substitution(U, y)


def main() -> None:
    """小さな例と、ピボット選択をしないと破綻する例を解く."""
    A = np.array([[2.0, 1.0, 1.0], [4.0, -6.0, 0.0], [-2.0, 7.0, 2.0]])
    b = np.array([5.0, -2.0, 9.0])
    print("例 1: 3 元連立一次方程式")
    print("ガウスの消去法の解:   ", gauss_elimination(A, b))
    print("numpy.linalg.solve: ", np.linalg.solve(A, b))
    print()

    # 例 2: 左上の成分が非常に小さい 2 x 2 行列（真の解はほぼ (1, 1)）
    print("例 2: A = [[δ, 1], [1, 1]], b = [1, 2]（真の解は x1 = 1/(1-δ), x2 = (1-2δ)/(1-δ)）")
    print("   δ        ピボット選択なしの解             誤差        ピボット選択ありの解             誤差")
    for e in range(2, 21, 2):
        delta = 10.0 ** (-e)
        A2 = np.array([[delta, 1.0], [1.0, 1.0]])
        b2 = np.array([1.0, 2.0])
        exact = np.array([1.0 / (1.0 - delta), (1.0 - 2.0 * delta) / (1.0 - delta)])
        x_np = gauss_elimination(A2, b2, pivoting=False)
        x_pp = gauss_elimination(A2, b2, pivoting=True)
        err_np = np.max(np.abs(x_np - exact))
        err_pp = np.max(np.abs(x_pp - exact))
        print(
            f"1e-{e:02d}  ({x_np[0]:.10f}, {x_np[1]:.10f})  {err_np:.2e}  "
            f"({x_pp[0]:.10f}, {x_pp[1]:.10f})  {err_pp:.2e}"
        )
    print(f"条件数 cond(A)（δ = 1e-20）: {np.linalg.cond(np.array([[1e-20, 1.0], [1.0, 1.0]])):.3f}")


if __name__ == "__main__":
    main()
