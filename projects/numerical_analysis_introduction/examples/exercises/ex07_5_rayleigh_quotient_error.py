"""問 7.5: 対称行列ではレイリー商の誤差が固有ベクトルの誤差の 2 乗に比例することを確かめる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def rayleigh_quotient(A: FloatArray, x: FloatArray) -> float:
    """レイリー商 x^T A x / x^T x を返す.

    Args:
        A: 正方行列。
        x: 零でないベクトル。

    Returns:
        レイリー商の値。
    """
    return float(x @ (A @ x)) / float(x @ x)


def main() -> None:
    """固有ベクトルに大きさ ε の摂動を加え、レイリー商の誤差を調べる."""
    rng = np.random.default_rng(0)
    n = 6
    Q, _ = np.linalg.qr(rng.standard_normal((n, n)))
    lam = np.array([10.0, 9.0, 5.0, 3.0, 2.0, 1.0])
    S = Q @ np.diag(lam) @ Q.T  # 対称行列
    N = S + np.triu(rng.standard_normal((n, n)), 1)  # 非対称行列（上三角部分を加える）
    v1 = Q[:, 0]  # S の固有値 10 の固有ベクトル
    d = rng.standard_normal(n)
    d -= (d @ v1) * v1  # 固有ベクトルに直交する摂動の方向
    d /= np.linalg.norm(d)

    # 非対称行列 N の、ある固有値と右固有ベクトル
    mu_all, W = np.linalg.eig(N)
    i = int(np.argmax(mu_all.real))
    mu_n = float(mu_all[i].real)
    w = W[:, i].real
    dn = rng.standard_normal(n)
    dn -= (dn @ w) / (w @ w) * w
    dn /= np.linalg.norm(dn)

    print(f"対称行列の固有値 λ = {lam[0]:.6f}、非対称行列の固有値 λ = {mu_n:.6f}（虚部 {abs(mu_all[i].imag):.1e}）")
    print(f"{'ε':>8} {'対称: |ρ - λ|':>14} {'比 /ε^2':>10} {'非対称: |ρ - λ|':>16} {'比 /ε':>10}")
    for eps in (1e-1, 1e-2, 1e-3, 1e-4, 1e-5):
        err_s = abs(rayleigh_quotient(S, v1 + eps * d) - lam[0])
        err_n = abs(rayleigh_quotient(N, w / np.linalg.norm(w) + eps * dn) - mu_n)
        print(f"{eps:8.0e} {err_s:14.3e} {err_s / eps**2:10.4f} {err_n:16.3e} {err_n / eps:10.4f}")


if __name__ == "__main__":
    main()
