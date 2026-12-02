"""問 5.5 の解答: ピボット選択をしないトーマス法が破綻する三重対角行列を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.linalg

Vector = npt.NDArray[np.float64]


def thomas(a: Vector, b: Vector, c: Vector, d: Vector) -> Vector:
    """トーマス法（本文の thomas.py と同じアルゴリズム）.

    Args:
        a: 下副対角（長さ n-1）。
        b: 対角（長さ n）。
        c: 上副対角（長さ n-1）。
        d: 右辺（長さ n）。

    Returns:
        解 x。

    Raises:
        ZeroDivisionError: ピボットが 0 になった場合。
    """
    n = len(b)
    cp = np.zeros(n - 1)
    dp = np.zeros(n)
    for i in range(n):
        denom = b[i] - (a[i - 1] * cp[i - 1] if i > 0 else 0.0)
        if denom == 0.0:
            raise ZeroDivisionError(f"第 {i} 段のピボットが 0 になった。")
        if i < n - 1:
            cp[i] = c[i] / denom
        dp[i] = (d[i] - (a[i - 1] * dp[i - 1] if i > 0 else 0.0)) / denom
    x = np.zeros(n)
    x[-1] = dp[-1]
    for i in range(n - 2, -1, -1):
        x[i] = dp[i] - cp[i] * x[i + 1]
    return x


def banded(a: Vector, b: Vector, c: Vector) -> npt.NDArray[np.float64]:
    """solve_banded に渡す帯行列の形式（3 x n）を作る."""
    ab = np.zeros((3, len(b)))
    ab[0, 1:] = c
    ab[1, :] = b
    ab[2, :-1] = a
    return ab


def is_diagonally_dominant(a: Vector, b: Vector, c: Vector) -> bool:
    """各行で |対角成分| >= |非対角成分の和| が成り立つか（優対角か）を返す."""
    off = np.zeros(len(b))
    off[1:] += np.abs(a)
    off[:-1] += np.abs(c)
    return bool(np.all(np.abs(b) >= off))


def main() -> None:
    """対角成分が 0 または非常に小さい三重対角行列で、トーマス法と solve_banded を比べる."""
    n = 6
    a = np.ones(n - 1)
    c = np.ones(n - 1)
    x_true = np.arange(1.0, n + 1)
    # 1 つ目は優対角（対角 3、非対角 1）。残りは対角 1 で、左上の成分 b_0 だけを変える
    cases = [(3.0, 3.0), (1.0, 1e-8), (1.0, 1e-12), (1.0, 1e-14), (1.0, 0.0)]
    for diag, b0 in cases:
        b = np.full(n, diag)
        b[0] = b0
        A = np.diag(b) + np.diag(a, -1) + np.diag(c, 1)
        d = A @ x_true  # 真の解が (1, 2, ..., n) になる右辺
        print(f"対角 {diag:g}, b_0 = {b0:g}: 優対角 = {is_diagonally_dominant(a, b, c)}, cond(A) = {np.linalg.cond(A):.3e}")
        try:
            x = thomas(a, b, c, d)
            print(f"  トーマス法:   誤差 {np.max(np.abs(x - x_true)):.3e}")
        except ZeroDivisionError as error:
            print(f"  トーマス法:   失敗（{error}）")
        x_ref = scipy.linalg.solve_banded((1, 1), banded(a, b, c), d)
        print(f"  solve_banded: 誤差 {np.max(np.abs(x_ref - x_true)):.3e}")


if __name__ == "__main__":
    main()
