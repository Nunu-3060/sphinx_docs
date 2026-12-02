"""問 7.6: 両端が自由なばね・質点系の固有振動（剛体モードと固有値 0）を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.linalg as sla

FloatArray = npt.NDArray[np.float64]


def free_chain_matrices(masses: FloatArray, springs: FloatArray) -> tuple[FloatArray, FloatArray]:
    """壁につながっていない（両端が自由な）ばね・質点系の剛性行列 K と質量行列 M を作る.

    m_0 - k_0 - m_1 - k_1 - ... - k_{N-2} - m_{N-1} のようにつながっている。

    Args:
        masses: 質量（長さ N）。
        springs: ばね定数（長さ N - 1）。

    Returns:
        剛性行列 K と質量行列 M の組。
    """
    N = len(masses)
    K = np.zeros((N, N))
    for i, k in enumerate(springs):
        # 質点 i と i+1 をつなぐばねの寄与
        K[i, i] += k
        K[i + 1, i + 1] += k
        K[i, i + 1] -= k
        K[i + 1, i] -= k
    return K, np.diag(masses.astype(np.float64))


def main() -> None:
    """固有値と固有モードを求め、固有値 0 のモードが全体の平行移動であることを確かめる."""
    masses = np.array([1.0, 2.0, 1.0, 3.0])
    springs = np.array([1.0, 2.0, 1.0])
    K, M = free_chain_matrices(masses, springs)
    print("K の各行の和:", K.sum(axis=1), "（すべて 0 なので K [1, 1, 1, 1]^T = 0）")
    lam, V = sla.eigh(K, M)
    print(f"固有値 ω^2: {lam}")
    for i in range(len(masses)):
        v = V[:, i] / np.max(np.abs(V[:, i]))
        v = v if v[0] > 0 else -v
        print(f"  ω_{i + 1} = {np.sqrt(max(lam[i], 0.0)):.6f}  モード {np.round(v, 4) + 0.0}")
    # 振動するモードは重心を動かさない: 1^T M v = 0（固有値 0 のモードと M に関して直交）
    print("各モードの運動量に相当する量 1^T M v:", np.round(np.ones(len(masses)) @ M @ V, 12) + 0.0)
    print(f"K の条件数（numpy.linalg.cond）: {np.linalg.cond(K):.2e}（K は特異）")


if __name__ == "__main__":
    main()
