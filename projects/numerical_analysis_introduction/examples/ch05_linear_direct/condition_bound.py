"""右辺の摂動に対する解の相対変化が条件数で抑えられることを確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Vector = npt.NDArray[np.float64]
Matrix = npt.NDArray[np.float64]


def matrix_with_condition(n: int, kappa: float, rng: np.random.Generator) -> Matrix:
    """2 ノルムの条件数が kappa の n x n 行列を作る.

    ランダムな直交行列 U, V と、1 から 1/kappa まで等比的に並ぶ特異値 Σ から A = U Σ V^T を作る。

    Args:
        n: 行列の大きさ。
        kappa: 条件数（1 以上）。
        rng: 乱数生成器。

    Returns:
        行列 A。
    """
    U, _ = np.linalg.qr(rng.standard_normal((n, n)))
    V, _ = np.linalg.qr(rng.standard_normal((n, n)))
    sigma = np.logspace(0.0, -np.log10(kappa), n)
    A: Matrix = U @ np.diag(sigma) @ V.T
    return A


def amplification(A: Matrix, b: Vector, db: Vector) -> float:
    """右辺の相対変化に対する解の相対変化の比を返す.

    (||δx|| / ||x||) / (||δb|| / ||b||) を 2 ノルムで計算する。ここで A x = b, A δx = δb。

    Args:
        A: 係数行列。
        b: 右辺。
        db: 右辺の摂動 δb。

    Returns:
        相対変化の比（条件数以下になるはず）。
    """
    x = np.linalg.solve(A, b)
    dx = np.linalg.solve(A, db)  # 線形なので A (x + δx) = b + δb から δx = A^{-1} δb
    return float((np.linalg.norm(dx) / np.linalg.norm(x)) / (np.linalg.norm(db) / np.linalg.norm(b)))


def random_ratios(A: Matrix, trials: int, rng: np.random.Generator) -> list[float]:
    """ランダムな右辺 b と摂動 δb について、相対変化の比を trials 回計算する.

    Args:
        A: 係数行列。
        trials: 試行回数。
        rng: 乱数生成器。

    Returns:
        相対変化の比の一覧。
    """
    n = A.shape[0]
    return [amplification(A, rng.standard_normal((n,)), rng.standard_normal((n,))) for _ in range(trials)]


def worst_ratio(A: Matrix) -> float:
    """相対変化の比が最大（= 条件数）になる b と δb で比を計算する.

    b を最大特異値に対応する左特異ベクトル u_1、δb を最小特異値に対応する左特異ベクトル u_n の方向にとる。

    Args:
        A: 係数行列。

    Returns:
        相対変化の比。
    """
    U, _, _ = np.linalg.svd(A)
    return amplification(A, U[:, 0], 1e-8 * U[:, -1])


def main() -> None:
    """ランダムな右辺と摂動での比と、最悪の場合（特異ベクトルの方向）の比を表示する."""
    rng = np.random.default_rng(1)
    n = 20
    trials = 1000
    print(f"n = {n}, ランダムな b と δb を {trials} 組ずつ試す")
    print("  κ(A)       比の中央値    比の最大値    最大値 / κ   最悪の場合の比 / κ")
    for e in range(2, 13, 2):
        kappa = 10.0**e
        A = matrix_with_condition(n, kappa, rng)
        ratios = random_ratios(A, trials, rng)
        worst = worst_ratio(A)
        print(
            f"  1e{e:+03d}    {np.median(ratios):.3e}     {np.max(ratios):.3e}     {np.max(ratios) / kappa:.3e}"
            f"    {worst / kappa:.6f}"
        )


if __name__ == "__main__":
    main()
