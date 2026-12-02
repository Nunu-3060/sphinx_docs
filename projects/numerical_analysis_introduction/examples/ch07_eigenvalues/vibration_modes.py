"""ばね・質点系の固有振動数と固有モードを一般化固有値問題 K v = ω^2 M v で求める."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.linalg as sla

FloatArray = npt.NDArray[np.float64]


def chain_matrices(masses: FloatArray, springs: FloatArray) -> tuple[FloatArray, FloatArray]:
    """両端を壁に固定した 1 次元のばね・質点系の剛性行列 K と質量行列 M を作る.

    壁 - k_0 - m_0 - k_1 - m_1 - ... - m_{N-1} - k_N - 壁 のようにつながっている。

    Args:
        masses: 質量 m_0, ..., m_{N-1}（長さ N）。
        springs: ばね定数 k_0, ..., k_N（長さ N + 1）。

    Returns:
        剛性行列 K（N x N の三重対角行列）と質量行列 M（対角行列）の組。
    """
    N = len(masses)
    K = np.zeros((N, N))
    for i in range(N):
        K[i, i] = springs[i] + springs[i + 1]  # 質点 i の両側のばね
        if i + 1 < N:
            K[i, i + 1] = K[i + 1, i] = -springs[i + 1]  # 質点 i と i+1 をつなぐばね
    return K, np.diag(masses.astype(np.float64))


def natural_modes(K: FloatArray, M: FloatArray) -> tuple[FloatArray, FloatArray]:
    """一般化固有値問題 K v = λ M v を解き、固有角振動数 ω = sqrt(λ) と固有モードを返す.

    Args:
        K: 対称な剛性行列。
        M: 対称正定値な質量行列。

    Returns:
        昇順の固有角振動数と、列が固有モード（V^T M V = I に正規化）の行列の組。
    """
    lam, V = sla.eigh(K, M)
    return np.sqrt(lam), V


def main() -> None:
    """一様な系で理論値と比べ、一様でない系の固有モードを求める."""
    # 一様な系: ω_j = 2 sqrt(k/m) sin(jπ / (2(N + 1)))
    N, m, k = 10, 1.0, 1.0
    K, M = chain_matrices(np.full(N, m), np.full(N + 1, k))
    omega, V = natural_modes(K, M)
    j = np.arange(1, N + 1)
    exact = 2.0 * np.sqrt(k / m) * np.sin(j * np.pi / (2 * (N + 1)))
    print(f"一様な系（N = {N}、m = {m}、k = {k}）の固有角振動数:")
    print(f"{'j':>3} {'計算値':>18} {'理論値':>18} {'差':>10}")
    for jj, w, e in zip(j, omega, exact):
        print(f"{jj:3d} {w:18.15f} {e:18.15f} {abs(w - e):10.2e}")
    print()

    # 一様でない系: 中央の質点だけ重い
    masses = np.array([1.0, 1.0, 4.0, 1.0, 1.0])
    springs = np.array([1.0, 2.0, 2.0, 2.0, 2.0, 1.0])
    K, M = chain_matrices(masses, springs)
    omega, V = natural_modes(K, M)
    print(f"一様でない系（質量 {masses}、ばね定数 {springs}）:")
    for i in range(len(masses)):
        v = V[:, i] / np.max(np.abs(V[:, i]))  # 表示のため最大振幅を 1 にそろえる
        v = v if v[0] > 0 else -v  # 固有ベクトルの符号は任意なので、左端の質点の変位を正にそろえる
        print(f"  ω_{i + 1} = {omega[i]:.6f}  モード {np.round(v, 3) + 0.0}")
    print(f"  ||V^T M V - I||_2 = {np.linalg.norm(V.T @ M @ V - np.eye(len(masses)), 2):.2e}（M に関して正規直交）")
    print(f"  ||V^T K V - diag(ω^2)||_2 = {np.linalg.norm(V.T @ K @ V - np.diag(omega**2), 2):.2e}")
    # 最も低い 2 つのモードだけを求める
    lam2 = sla.eigh(K, M, eigvals_only=True, subset_by_index=[0, 1])
    print(f"  subset_by_index=[0, 1] で求めた最も低い 2 つ: ω = {np.sqrt(lam2)}")


if __name__ == "__main__":
    main()
