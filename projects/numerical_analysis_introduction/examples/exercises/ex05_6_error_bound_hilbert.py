"""問 5.6 の解答: ヒルベルト行列で誤差の評価式の等号が成り立つ右辺と摂動を作る."""

from __future__ import annotations

import numpy as np
import scipy.linalg


def main() -> None:
    """8 次のヒルベルト行列で、ランダムな摂動と最悪の摂動の拡大率を比べる."""
    n = 8
    H = scipy.linalg.hilbert(n)
    U, s, _ = np.linalg.svd(H)
    kappa = s[0] / s[-1]
    print(f"n = {n}: κ_2(H) = σ_1 / σ_n = {kappa:.4e}")
    eta = 1e-10  # 右辺の相対摂動の大きさ

    def ratio(b: np.ndarray, db: np.ndarray) -> float:
        """(||δx|| / ||x||) / (||δb|| / ||b||) を求める."""
        x = np.linalg.solve(H, b)
        dx = np.linalg.solve(H, db)  # 線形なので δx = H^{-1} δb（解き直して差をとると丸め誤差に埋もれる）
        return float((np.linalg.norm(dx) / np.linalg.norm(x)) / (np.linalg.norm(db) / np.linalg.norm(b)))

    rng = np.random.default_rng(4)
    randoms = []
    for _ in range(100):
        b = rng.standard_normal(n)
        db = rng.standard_normal(n)
        db *= eta * np.linalg.norm(b) / np.linalg.norm(db)
        randoms.append(ratio(b, db))
    print(f"ランダムな b, δb（100 組）: 拡大率の最大値 = {max(randoms):.4e}（κ の {max(randoms) / kappa:.2e} 倍）")

    # 最悪の場合: b = u_1（最大特異値の方向）、δb = η u_n（最小特異値の方向）
    worst = ratio(U[:, 0], eta * U[:, -1])
    print(f"b = u_1, δb = η u_n:        拡大率 = {worst:.4e}（κ の {worst / kappa:.4f} 倍）")

    # 逆に b = u_n, δb = η u_1 なら解はほとんど変わらない
    best = ratio(U[:, -1], eta * U[:, 0])
    print(f"b = u_n, δb = η u_1:        拡大率 = {best:.4e}（1/κ = {1.0 / kappa:.4e}）")


if __name__ == "__main__":
    main()
