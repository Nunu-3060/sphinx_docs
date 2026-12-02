"""問 6.5: 固有値の分布と共役勾配法の反復回数の関係（固有値が集中していると速い）を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]


def cg_history(A: FloatArray, b: FloatArray, maxiter: int) -> list[float]:
    """共役勾配法を maxiter 回まで反復し、相対残差の履歴を返す（相対残差 < 1e-10 で止める）.

    Args:
        A: 対称正定値行列。
        b: 右辺のベクトル。
        maxiter: 反復回数の上限。

    Returns:
        各反復（初期値を含む）の相対残差のリスト。
    """
    x = np.zeros_like(b)
    r = b.copy()
    p = r.copy()
    rr = float(r @ r)
    bnorm = float(np.linalg.norm(b))
    history = [1.0]
    for _ in range(maxiter):
        Ap = A @ p
        alpha = rr / float(p @ Ap)
        x += alpha * p
        r -= alpha * Ap
        rr_new = float(r @ r)
        history.append(float(np.sqrt(rr_new)) / bnorm)
        if history[-1] < 1e-10:
            break
        p = r + (rr_new / rr) * p
        rr = rr_new
    return history


def matrix_with_eigenvalues(lam: FloatArray, rng: np.random.Generator) -> FloatArray:
    """固有値 lam を持つ対称行列 Q diag(lam) Q^T を作る.

    Args:
        lam: 固有値の配列。
        rng: 乱数生成器（直交行列 Q を作るのに使う）。

    Returns:
        対称正定値行列。
    """
    Q, _ = np.linalg.qr(rng.standard_normal((len(lam), len(lam))))
    return np.asarray(Q @ np.diag(lam) @ Q.T, dtype=np.float64)


def main() -> None:
    """条件数が同じ 100 で、固有値の分布だけが違う 3 つの行列を比べる."""
    rng = np.random.default_rng(0)
    N = 300
    b = rng.standard_normal(N)
    cases = {
        "一様に分布（1〜100）": np.linspace(1.0, 100.0, N),
        "5 つの値に集中": rng.choice(np.array([1.0, 3.0, 10.0, 30.0, 100.0]), size=N),
        "1 付近に集中 + 外れ値 3 個": np.concatenate([1.0 + 0.01 * rng.random(N - 3), [30.0, 60.0, 100.0]]),
    }
    print(f"N = {N}、条件数はどれも約 100、停止条件: 相対残差 < 1e-10")
    print(f"{'反復回数':>8} {'異なる固有値の数':>16}  固有値の分布")
    for name, lam in cases.items():
        A = matrix_with_eigenvalues(lam, rng)
        hist = cg_history(A, b, maxiter=N)
        distinct = len(np.unique(np.round(lam, 12)))
        print(f"{len(hist) - 1:8d} {distinct:16d}  {name}")


if __name__ == "__main__":
    main()
