"""ランク落ちした最小二乗問題を特異値分解（lstsq・pinv）で解き、最小ノルム解を確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


def truncated_svd_solve(A: Array, b: Array, rtol: float) -> tuple[Array, int]:
    """特異値分解を使い、小さい特異値を切り捨てて最小二乗解を求める.

    sigma_k > rtol * sigma_max の成分だけを使い c = sum_k (u_k^T b / sigma_k) v_k とする。

    Args:
        A: m x n の係数行列。
        b: 長さ m の右辺。
        rtol: 特異値を切り捨てる相対的なしきい値。

    Returns:
        (解 c, 使った特異値の数 = 数値的なランク)。
    """
    U, s, Vt = np.linalg.svd(A, full_matrices=False)
    r = int(np.sum(s > rtol * s[0]))
    c: Array = Vt[:r].T @ ((U[:, :r].T @ b) / s[:r])
    return c, r


def main() -> None:
    """ちょうどランク落ちする行列と、ほぼランク落ちする行列を比べる."""
    rng = np.random.default_rng(0)
    t = np.linspace(0.0, 1.0, 8)
    b = 1.0 + 2.0 * t + 0.05 * rng.standard_normal(t.size)

    # 3 列目 = 1 列目 + 2 * 2 列目（ちょうどランク 2）
    A = np.column_stack([np.ones_like(t), t, 1.0 + 2.0 * t])
    print("特異値:", np.array2string(np.linalg.svd(A, compute_uv=False), precision=3))
    c, _res, rank, _sv = np.linalg.lstsq(A, b, rcond=None)
    print(f"lstsq のランク: {rank}")
    print("lstsq の解      :", np.array2string(c, precision=6))
    print("pinv(A) @ b     :", np.array2string(np.linalg.pinv(A) @ b, precision=6))
    # 零空間の方向 (1, 2, -1) を足しても残差は変わらないが、ノルムは大きくなる
    z = np.array([1.0, 2.0, -1.0])
    for c_other in (c, c + z):
        print(f"  解 {np.array2string(c_other, precision=4):<32s} 残差 {np.linalg.norm(A @ c_other - b):.6f}"
              f"  ノルム {np.linalg.norm(c_other):.4f}")

    # 3 列目にごく小さい揺らぎを加えた「ほぼランク落ち」の行列
    A2 = A.copy()
    A2[:, 2] += 1e-10 * rng.standard_normal(t.size)
    print()
    print("ほぼランク落ちの行列の特異値:", np.array2string(np.linalg.svd(A2, compute_uv=False), precision=3))
    c_full, _res, rank_full, _sv = np.linalg.lstsq(A2, b, rcond=None)
    c_trunc, rank_trunc = truncated_svd_solve(A2, b, rtol=1e-8)
    print(f"切り捨てなし（rcond=None, ランク {rank_full}）: {np.array2string(c_full, precision=4)}")
    print(f"  残差 {np.linalg.norm(A2 @ c_full - b):.6f}  ノルム {np.linalg.norm(c_full):.3e}")
    print(f"切り捨てあり（rtol=1e-8, ランク {rank_trunc}）: {np.array2string(c_trunc, precision=4)}")
    print(f"  残差 {np.linalg.norm(A2 @ c_trunc - b):.6f}  ノルム {np.linalg.norm(c_trunc):.3e}")
    c_rcond, _res, rank_rcond, _sv = np.linalg.lstsq(A2, b, rcond=1e-8)
    print(f"lstsq(rcond=1e-8) との差: {np.linalg.norm(c_rcond - c_trunc):.3e}（ランク {rank_rcond}）")


if __name__ == "__main__":
    main()
