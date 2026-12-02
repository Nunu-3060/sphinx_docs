"""べき乗法・逆反復法・レイリー商反復で固有値と固有ベクトルを求める."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import numpy.typing as npt
import scipy.linalg as sla

FloatArray = npt.NDArray[np.float64]


@dataclass
class EigenIteration:
    """固有値の反復法の結果.

    Attributes:
        value: 固有値の近似（レイリー商）。
        vector: 固有ベクトルの近似（2 ノルムで正規化）。
        history: 各反復の固有値の近似の履歴。
    """

    value: float
    vector: FloatArray
    history: list[float] = field(default_factory=list)


def rayleigh_quotient(A: FloatArray, x: FloatArray) -> float:
    """レイリー商 x^T A x / x^T x を返す.

    Args:
        A: 正方行列（対称行列を想定）。
        x: 零でないベクトル。

    Returns:
        レイリー商の値。
    """
    return float(x @ (A @ x)) / float(x @ x)


def power_method(A: FloatArray, x0: FloatArray, maxiter: int = 1000, tol: float = 1e-10) -> EigenIteration:
    """べき乗法で絶対値が最大の固有値と固有ベクトルを求める.

    Args:
        A: 正方行列。
        x0: 初期ベクトル（求めたい固有ベクトルの成分を含むこと）。
        maxiter: 反復回数の上限。
        tol: 相対残差 ||A x - λ x|| / |λ| がこれ未満になったら止める。

    Returns:
        固有値・固有ベクトルの近似と履歴。
    """
    x = x0 / np.linalg.norm(x0)
    lam = rayleigh_quotient(A, x)
    history = [lam]
    for _ in range(maxiter):
        y = A @ x  # 行列をかけると、絶対値の大きい固有値の成分ほど大きく増える
        x = y / np.linalg.norm(y)  # 桁あふれを防ぐため毎回正規化する
        lam = rayleigh_quotient(A, x)
        history.append(lam)
        if np.linalg.norm(A @ x - lam * x) < tol * abs(lam):  # 残差で収束を判定する
            break
    return EigenIteration(lam, x, history)


def inverse_iteration(
    A: FloatArray, sigma: float, x0: FloatArray, maxiter: int = 1000, tol: float = 1e-10
) -> EigenIteration:
    """シフト付き逆反復法で σ に最も近い固有値と固有ベクトルを求める.

    A - σI の LU 分解を最初に 1 回だけ計算し、各反復では前進・後退代入だけを行う。

    Args:
        A: 正方行列。
        sigma: シフト（求めたい固有値の近くの値）。
        x0: 初期ベクトル。
        maxiter: 反復回数の上限。
        tol: 相対残差 ||A x - λ x|| / |λ| がこれ未満になったら止める。

    Returns:
        固有値・固有ベクトルの近似と履歴。
    """
    n = A.shape[0]
    lu_piv = sla.lu_factor(A - sigma * np.eye(n))
    x = x0 / np.linalg.norm(x0)
    lam = rayleigh_quotient(A, x)
    history = [lam]
    for _ in range(maxiter):
        y = sla.lu_solve(lu_piv, x)  # (A - σI) y = x を解く = (A - σI)^{-1} をかける
        x = y / np.linalg.norm(y)
        lam = rayleigh_quotient(A, x)
        history.append(lam)
        if np.linalg.norm(A @ x - lam * x) < tol * abs(lam):  # 残差で収束を判定する
            break
    return EigenIteration(lam, x, history)


def rayleigh_quotient_iteration(A: FloatArray, x0: FloatArray, maxiter: int = 50, tol: float = 1e-14) -> EigenIteration:
    """レイリー商反復: シフトを毎回レイリー商に取り替える逆反復法.

    Args:
        A: 対称行列。
        x0: 初期ベクトル。
        maxiter: 反復回数の上限。
        tol: 相対残差 ||A x - μ x|| / |μ| がこれ未満になったら止める。

    Returns:
        固有値・固有ベクトルの近似と履歴。
    """
    n = A.shape[0]
    x = x0 / np.linalg.norm(x0)
    mu = rayleigh_quotient(A, x)
    history = [mu]
    for _ in range(maxiter):
        if np.linalg.norm(A @ x - mu * x) < tol * abs(mu):
            break
        # A - μI は解に近づくほど特異に近づくが、解ける限り方向は正しく求まる
        y = np.linalg.solve(A - mu * np.eye(n), x)
        x = y / np.linalg.norm(y)
        mu = rayleigh_quotient(A, x)
        history.append(mu)
    return EigenIteration(mu, x, history)


def symmetric_test_matrix(eigenvalues: FloatArray, seed: int = 0) -> FloatArray:
    """指定した固有値を持つ対称行列 Q diag(λ) Q^T を作る（Q は乱数で作る直交行列）.

    Args:
        eigenvalues: 固有値の配列。
        seed: 乱数のシード。

    Returns:
        対称行列。
    """
    rng = np.random.default_rng(seed)
    n = len(eigenvalues)
    Q, _ = np.linalg.qr(rng.standard_normal((n, n)))
    return np.asarray(Q @ np.diag(eigenvalues) @ Q.T, dtype=np.float64)


def main() -> None:
    """3 つの反復法の収束の速さを比べる."""
    lam = np.array([10.0, 9.0, 5.0, 3.0, 2.0, 1.0])
    A = symmetric_test_matrix(lam)
    x0 = np.ones(len(lam))
    print("固有値:", lam)
    print()
    pm = power_method(A, x0)
    print(f"べき乗法: λ ≈ {pm.value:.15f}、反復 {len(pm.history) - 1} 回（|λ2/λ1| = {lam[1] / lam[0]:.2f}）")
    ii = inverse_iteration(A, 9.8, x0)
    print(f"逆反復法（σ = 9.8）: λ ≈ {ii.value:.15f}、反復 {len(ii.history) - 1} 回"
          f"（|λ1 - σ| / |λ2 - σ| = {abs(lam[0] - 9.8) / abs(lam[1] - 9.8):.2f}）")
    ii5 = inverse_iteration(A, 4.6, x0)
    print(f"逆反復法（σ = 4.6）: λ ≈ {ii5.value:.15f}、反復 {len(ii5.history) - 1} 回"
          f"（|λ3 - σ| / |λ4 - σ| = {abs(lam[2] - 4.6) / abs(lam[3] - 4.6):.2f}）")
    rq = rayleigh_quotient_iteration(A, x0)
    print(f"レイリー商反復: λ ≈ {rq.value:.15f}、反復 {len(rq.history) - 1} 回")
    print()
    print("レイリー商反復の固有値の近似と、収束先の固有値 5 との差:")
    for k, mu in enumerate(rq.history):
        print(f"  k = {k}: μ = {mu:.15f}、誤差 {abs(mu - lam[2]):.3e}")


if __name__ == "__main__":
    main()
