"""ヘッセンベルグ化とシフト付き QR 法で対称行列の固有値を求める."""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import numpy.typing as npt

from householder_qr import householder_qr, householder_vector

FloatArray = npt.NDArray[np.float64]


def hessenberg_reduction(A: FloatArray) -> tuple[FloatArray, FloatArray]:
    """ハウスホルダー変換による相似変換で上ヘッセンベルグ行列 H = Q^T A Q を作る.

    対称行列なら H は三重対角行列になる。

    Args:
        A: 正方行列。

    Returns:
        上ヘッセンベルグ行列 H と直交行列 Q の組（A = Q H Q^T）。
    """
    n = A.shape[0]
    H = A.astype(np.float64).copy()
    Q = np.eye(n)
    for k in range(n - 2):
        v = householder_vector(H[k + 1:, k])  # 第 k 列の対角より 2 つ以上下を零にする
        vv = float(v @ v)
        if vv == 0.0:
            continue
        w = 2.0 * v / vv
        # 相似変換 H <- P H P（P = I - 2 v v^T / v^T v は対称な直交行列）
        H[k + 1:, :] -= np.outer(w, v @ H[k + 1:, :])  # 左から P をかける
        H[:, k + 1:] -= np.outer(H[:, k + 1:] @ v, w)  # 右から P をかける
        H[k + 2:, k] = 0.0
        Q[:, k + 1:] -= np.outer(Q[:, k + 1:] @ v, w)
    return H, Q


def qr_unshifted(A: FloatArray, iterations: int) -> tuple[FloatArray, list[FloatArray]]:
    """シフトなしの QR 法: A_k = Q_k R_k, A_{k+1} = R_k Q_k を決まった回数だけ繰り返す.

    Args:
        A: 正方行列。
        iterations: 反復回数。

    Returns:
        最後の A_k と、各反復の副対角成分の絶対値 |a_{i+1,i}| の履歴の組。
    """
    Ak = A.astype(np.float64).copy()
    history = [np.abs(np.diag(Ak, -1))]
    for _ in range(iterations):
        Q, R = householder_qr(Ak)
        Ak = R @ Q  # = Q^T A_k Q（相似変換なので固有値は変わらない）
        history.append(np.abs(np.diag(Ak, -1)))
    return Ak, history


def wilkinson_shift(a: float, b: float, c: float) -> float:
    """2 x 2 の対称行列 [[a, b], [b, c]] の固有値のうち c に近いほう（ウィルキンソンのシフト）.

    Args:
        a: 左上の成分。
        b: 非対角成分。
        c: 右下の成分。

    Returns:
        シフトの値。
    """
    d = (a - c) / 2.0
    s = 1.0 if d >= 0 else -1.0
    return float(c - s * b * b / (abs(d) + np.hypot(d, b)))


@dataclass
class ShiftedQRResult:
    """シフト付き QR 法の結果.

    Attributes:
        eigenvalues: 求めた固有値（求まった順）。
        iterations: 固有値ごとの反復回数。
        last_subdiag: 各反復での注目している副対角成分 |h_{m,m-1}| の履歴。
    """

    eigenvalues: list[float] = field(default_factory=list)
    iterations: list[int] = field(default_factory=list)
    last_subdiag: list[float] = field(default_factory=list)


def qr_shifted_symmetric(A: FloatArray, shift: str = "wilkinson", tol: float = 1e-14,
                         maxiter: int = 500) -> ShiftedQRResult:
    """三重対角化してからシフト付き QR 法と減次（デフレーション）で対称行列の固有値を求める.

    Args:
        A: 対称行列。
        shift: "wilkinson"（ウィルキンソンのシフト）または "rayleigh"（右下の対角成分をシフトにする）。
        tol: 副対角成分がこの相対値未満になったら零とみなして減次する。
        maxiter: 固有値 1 つあたりの反復回数の上限。

    Returns:
        固有値・反復回数・副対角成分の履歴。
    """
    H, _ = hessenberg_reduction(A)
    result = ShiftedQRResult()
    m = H.shape[0]
    while m > 1:
        count = 0
        while count < maxiter:
            sub = abs(H[m - 1, m - 2])
            result.last_subdiag.append(float(sub))
            if sub < tol * (abs(H[m - 1, m - 1]) + abs(H[m - 2, m - 2])):
                break
            if shift == "wilkinson":
                mu = wilkinson_shift(H[m - 2, m - 2], H[m - 1, m - 2], H[m - 1, m - 1])
            else:
                mu = float(H[m - 1, m - 1])
            Im = np.eye(m)
            Q, R = householder_qr(H[:m, :m] - mu * Im)
            H[:m, :m] = R @ Q + mu * Im
            count += 1
        result.eigenvalues.append(float(H[m - 1, m - 1]))  # 右下の成分が固有値に収束した
        result.iterations.append(count)
        m -= 1  # 最後の行と列を取り除いて小さな行列で続ける
    result.eigenvalues.append(float(H[0, 0]))
    result.iterations.append(0)
    return result


def test_matrix() -> FloatArray:
    """固有値 6, 5, 4, 3, 2, 1 を持つ 6 x 6 の対称行列を作る（乱数で作った直交行列で回転する）.

    Returns:
        対称行列。
    """
    rng = np.random.default_rng(3)
    Q, _ = np.linalg.qr(rng.standard_normal((6, 6)))
    return np.asarray(Q @ np.diag([6.0, 5.0, 4.0, 3.0, 2.0, 1.0]) @ Q.T, dtype=np.float64)


def main() -> None:
    """ヘッセンベルグ化・シフトなし QR 法・シフト付き QR 法を試す."""
    np.set_printoptions(precision=4, suppress=True, linewidth=100)
    A = test_matrix()
    H, Q = hessenberg_reduction(A)
    print("三重対角化した行列 H = Q^T A Q:")
    print(np.round(H, 4) + 0.0)  # + 0.0 で -0.0 の表示を 0.0 にする
    print(f"||A - Q H Q^T||_2 = {np.linalg.norm(A - Q @ H @ Q.T, 2):.3e}")
    print()

    for k in (10, 50, 200):
        Ak, hist = qr_unshifted(A, k)
        print(f"シフトなし QR 法 {k:3d} 回: 対角成分 {np.diag(Ak)}、副対角成分の最大値 {hist[-1].max():.2e}")
    print()

    res = qr_shifted_symmetric(A)
    print("ウィルキンソンのシフト付き QR 法（求まった順）:")
    for lam, it in zip(res.eigenvalues, res.iterations):
        print(f"  λ = {lam:.15f}（反復 {it} 回）")
    print(f"  反復回数の合計: {sum(res.iterations)}")
    exact = np.linalg.eigvalsh(A)
    print(f"  numpy.linalg.eigvalsh との差の最大値: {np.max(np.abs(np.sort(res.eigenvalues) - exact)):.3e}")
    print()

    # 右下の成分をそのままシフトにすると止まってしまう例
    B = np.array([[0.0, 1.0], [1.0, 0.0]])
    rb = qr_shifted_symmetric(B, shift="rayleigh", maxiter=20)
    rw = qr_shifted_symmetric(B, shift="wilkinson")
    print("B = [[0, 1], [1, 0]]:")
    print(f"  右下の成分をシフト: 副対角成分 {rb.last_subdiag[-1]:.3f}（20 回で収束せず）")
    print(f"  ウィルキンソンのシフト: 反復 {rw.iterations[0]} 回で λ = {rw.eigenvalues}")


if __name__ == "__main__":
    main()
