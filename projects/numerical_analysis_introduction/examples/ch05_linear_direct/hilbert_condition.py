"""ヒルベルト行列の条件数と、連立一次方程式の解の誤差の関係を調べる."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt
import scipy.linalg

EPS = float(np.finfo(np.float64).eps)  # 計算機イプシロン 2^-52


def hilbert_experiment(n: int) -> tuple[float, float, float]:
    """n 次のヒルベルト行列 H で H x = H (1, ..., 1)^T を解き、誤差を調べる.

    Args:
        n: 行列の大きさ。

    Returns:
        2 ノルムの条件数、解の相対誤差、相対残差 ||b - H x|| / ||b|| の組。
    """
    H = scipy.linalg.hilbert(n)
    x_true = np.ones(n)
    b = H @ x_true
    x: npt.NDArray[np.float64] = np.linalg.solve(H, b)
    kappa = float(np.linalg.cond(H))
    rel_err = float(np.linalg.norm(x - x_true) / np.linalg.norm(x_true))
    rel_res = float(np.linalg.norm(b - H @ x) / np.linalg.norm(b))
    return kappa, rel_err, rel_res


def main() -> None:
    """n = 2, ..., 13 のヒルベルト行列で、条件数・誤差・残差を表示する."""
    print(" n   cond(H)      相対誤差     κ·ε          相対残差     κ·(相対残差)")
    for n in range(2, 14):
        kappa, rel_err, rel_res = hilbert_experiment(n)
        print(f"{n:2d}  {kappa:.3e}    {rel_err:.3e}    {kappa * EPS:.3e}    {rel_res:.3e}    {kappa * rel_res:.3e}")


if __name__ == "__main__":
    main()
