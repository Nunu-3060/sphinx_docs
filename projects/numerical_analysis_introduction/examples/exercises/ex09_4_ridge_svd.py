"""問 9.4: 特異値分解の「フィルター係数」でリッジ回帰の解を求め、拡大行列による解と比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


def ridge_svd(A: Array, b: Array, lam: float) -> tuple[Array, Array]:
    """A = U Σ V^T を使い c = Σ_k f_k (u_k^T b / σ_k) v_k、f_k = σ_k^2 / (σ_k^2 + λ) で解く.

    Args:
        A: m x n の係数行列。
        b: 長さ m の右辺。
        lam: 正則化パラメータ。

    Returns:
        (リッジ回帰の解, フィルター係数 f_k)。
    """
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    f = s**2 / (s**2 + lam)
    c: Array = Vt.T @ (f * (U.T @ b) / s)
    return c, f


def ridge_augmented(A: Array, b: Array, lam: float) -> Array:
    """拡大行列 [A; sqrt(λ) I] の最小二乗問題として解く（本文の ridge_solve と同じ）."""
    n = A.shape[1]
    A_aug = np.vstack([A, np.sqrt(lam) * np.eye(n)])
    b_aug = np.concatenate([b, np.zeros(n)])
    c: Array = np.linalg.lstsq(A_aug, b_aug, rcond=None)[0]
    return c


def main() -> None:
    """本文と同じデータ（20 点、15 次）でフィルター係数と解の一致を確かめる."""
    rng = np.random.default_rng(4)
    x = np.sort(rng.uniform(0.0, 1.0, 20))
    y = np.sin(2.0 * np.pi * x) + 0.15 * rng.standard_normal(20)
    A = np.vander(2.0 * x - 1.0, 16, increasing=True)
    np.set_printoptions(linewidth=110)
    s = np.linalg.svd(A, compute_uv=False)
    print("特異値 σ_k:", np.array2string(s, precision=2))
    for lam in [1e-8, 1e-2, 1.0]:
        c_svd, f = ridge_svd(A, y, lam)
        c_aug = ridge_augmented(A, y, lam)
        rel = np.linalg.norm(c_svd - c_aug) / np.linalg.norm(c_aug)
        print(f"λ = {lam:.0e}: フィルター係数 f_k =", np.array2string(f, precision=2))
        print(f"           2 つの解の相対差 {rel:.2e}、係数のノルム {np.linalg.norm(c_svd):.3e}")


if __name__ == "__main__":
    main()
