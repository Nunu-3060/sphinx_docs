"""リッジ回帰（正則化した最小二乗法）で高次の多項式近似の過学習を抑える."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

from polynomial_fit import design_matrix, load_datasets, rmse

Array = npt.NDArray[np.float64]


def ridge_solve(A: Array, b: Array, lam: float) -> Array:
    """min ||A c - b||^2 + lam ||c||^2 を解く.

    正規方程式 (A^T A + lam I) c = A^T b を作らず、
    拡大した行列 [A; sqrt(lam) I] の通常の最小二乗問題として解く（条件数を 2 乗しない）。

    Args:
        A: m x n の係数行列。
        b: 長さ m の右辺。
        lam: 正則化パラメータ（lam >= 0）。

    Returns:
        リッジ回帰の解 c。
    """
    n = A.shape[1]
    A_aug = np.vstack([A, np.sqrt(lam) * np.eye(n)])
    b_aug = np.concatenate([b, np.zeros(n)])
    c: Array = np.linalg.lstsq(A_aug, b_aug, rcond=None)[0]
    return c


def main() -> None:
    """15 次の多項式で正則化パラメータを変え、訓練誤差・検証誤差・係数のノルムを表示する."""
    degree = 15
    x_train, y_train, x_val, y_val = load_datasets()
    A = design_matrix(x_train, degree)
    A_val = design_matrix(x_val, degree)
    print(f"{degree} 次の多項式のリッジ回帰（データは polynomial_fit.py と同じ）")
    print(f"{'lambda':>8s} {'訓練 RMSE':>10s} {'検証 RMSE':>10s} {'係数のノルム':>12s}")
    best = (0.0, np.inf)
    for lam in [0.0] + [10.0**k for k in range(-10, 2)]:
        c = ridge_solve(A, y_train, lam)
        e_train = rmse(A @ c, y_train)
        e_val = rmse(A_val @ c, y_val)
        print(f"{lam:8.0e} {e_train:10.4f} {e_val:10.4f} {np.linalg.norm(c):12.3e}")
        if e_val < best[1]:
            best = (lam, e_val)
    print(f"検証 RMSE が最小の lambda: {best[0]:.0e}（RMSE {best[1]:.4f}）")

    # 正規方程式で解いた場合と比べる（lambda が小さいと条件数が大きく、差が出る）
    for lam in [1e-10, 1e-4]:
        c_ne = np.linalg.solve(A.T @ A + lam * np.eye(degree + 1), A.T @ y_train)
        c_aug = ridge_solve(A, y_train, lam)
        rel = np.linalg.norm(c_ne - c_aug) / np.linalg.norm(c_aug)
        print(f"lambda = {lam:.0e}: 正規方程式と拡大行列の解の相対差 {rel:.2e}")


if __name__ == "__main__":
    main()
