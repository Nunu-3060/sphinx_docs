"""ハウスホルダー変換で QR 分解を計算し、グラム・シュミット法と直交性を比べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.linalg as sla

FloatArray = npt.NDArray[np.float64]


def householder_vector(x: FloatArray) -> FloatArray:
    """H x = -sign(x_1) ||x|| e_1 となるハウスホルダー変換 H = I - 2 v v^T / (v^T v) の v を返す.

    v = x + sign(x_1) ||x|| e_1 とする。符号を x_1 と同じにするのは、v_1 の計算で桁落ちを避けるため。

    Args:
        x: 零でないベクトル。

    Returns:
        ハウスホルダーベクトル v（正規化はしない）。
    """
    v = x.astype(np.float64).copy()
    s = 1.0 if x[0] >= 0 else -1.0
    v[0] += s * np.linalg.norm(x)
    return v


def householder_qr(A: FloatArray) -> tuple[FloatArray, FloatArray]:
    """ハウスホルダー変換を左から順にかけて A = QR と分解する.

    Args:
        A: m x n 行列（m >= n）。

    Returns:
        直交行列 Q（m x m）と上三角行列 R（m x n）の組。
    """
    m, n = A.shape
    R = A.astype(np.float64).copy()
    Q = np.eye(m)
    for k in range(min(m - 1, n)):
        v = householder_vector(R[k:, k])
        vv = float(v @ v)
        if vv == 0.0:
            continue  # 列がすでに零なら変換は不要
        # H を行列として作らずに、R の右下の部分 R[k:, k:] へ H = I - 2 v v^T / (v^T v) をかける
        R[k:, k:] -= np.outer(2.0 * v / vv, v @ R[k:, k:])
        R[k + 1:, k] = 0.0  # 丸め誤差で残る小さな値を零にする
        # Q = H_1 H_2 ... H_k を右からかけて累積する
        Q[:, k:] -= np.outer(Q[:, k:] @ v, 2.0 * v / vv)
    return Q, R


def classical_gram_schmidt(A: FloatArray) -> tuple[FloatArray, FloatArray]:
    """古典的グラム・シュミット法による QR 分解（比較用）.

    Args:
        A: m x n 行列（列は 1 次独立）。

    Returns:
        正規直交な列を持つ Q（m x n）と上三角行列 R（n x n）の組。
    """
    m, n = A.shape
    Q = np.zeros((m, n))
    R = np.zeros((n, n))
    for j in range(n):
        R[:j, j] = Q[:, :j].T @ A[:, j]  # 元の列 a_j と、それまでの q_i との内積
        w = A[:, j] - Q[:, :j] @ R[:j, j]
        R[j, j] = np.linalg.norm(w)
        Q[:, j] = w / R[j, j]
    return Q, R


def main() -> None:
    """ハウスホルダー変換による QR 分解を確かめ、直交性の失われ方を比べる."""
    x = np.array([3.0, 1.0, 5.0, 1.0])
    v = householder_vector(x)
    Hx = x - 2.0 * v * (v @ x) / (v @ v)
    print(f"x = {x}、||x|| = {np.linalg.norm(x):.1f}")
    print(f"H x = {np.round(Hx, 12)}")
    print()

    rng = np.random.default_rng(1)
    A = rng.standard_normal((6, 4))
    Q, R = householder_qr(A)
    print("6 x 4 の乱数行列の QR 分解:")
    print(f"  ||A - QR||_2 / ||A||_2 = {np.linalg.norm(A - Q @ R, 2) / np.linalg.norm(A, 2):.3e}")
    print(f"  ||Q^T Q - I||_2       = {np.linalg.norm(Q.T @ Q - np.eye(6), 2):.3e}")
    print(f"  R の対角成分: {np.round(np.diag(R), 6)}")
    _, R_np = np.linalg.qr(A)
    print(f"  numpy.linalg.qr の R の対角成分: {np.round(np.diag(R_np), 6)}")
    print()

    print("ヒルベルト行列での直交性 ||Q^T Q - I||_2 の比較:")
    print(f"{'n':>4} {'条件数':>10} {'ハウスホルダー':>14} {'グラム・シュミット':>18}")
    for n in (4, 6, 8, 10, 12):
        H = sla.hilbert(n)
        Qh, _ = householder_qr(H)
        Qg, _ = classical_gram_schmidt(H)
        eh = np.linalg.norm(Qh.T @ Qh - np.eye(n), 2)
        eg = np.linalg.norm(Qg.T @ Qg - np.eye(n), 2)
        print(f"{n:4d} {np.linalg.cond(H):10.2e} {eh:14.2e} {eg:18.2e}")


if __name__ == "__main__":
    main()
