"""共役勾配法の反復回数が条件数にどう依存するかを 2 次元ポアソン方程式で調べる."""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from conjugate_gradient import conjugate_gradient, ssor_preconditioner, steepest_descent
from sparse_poisson_matrix import poisson_condition_number, poisson_matrix_2d, poisson_rhs_2d

RTOL = 1e-8  # 停止条件の相対残差


@dataclass
class ConditionRow:
    """格子 1 つ分の実験結果.

    Attributes:
        n: 1 方向の内部の格子点の数。
        kappa: 係数行列の条件数 κ_2(A)。
        sd: 最急降下法の反復回数（調べない格子では -1）。
        cg: 共役勾配法の反復回数。
        ssor1: SSOR 前処理（ω = 1）付き共役勾配法の反復回数。
        ssor_tuned: SSOR 前処理（ω = 2 / (1 + 2 sin(πh))）付き共役勾配法の反復回数。
        bound: 誤差の上界の式から見積もった共役勾配法の反復回数。
    """

    n: int
    kappa: float
    sd: int
    cg: int
    ssor1: int
    ssor_tuned: int
    bound: int


def cg_iteration_bound(kappa: float, eps: float) -> int:
    """2 (√κ - 1)^k / (√κ + 1)^k <= eps となる最小の k を返す.

    Args:
        kappa: 条件数。
        eps: 誤差（A ノルム）を減らしたい割合。

    Returns:
        上界の式から見積もった反復回数。
    """
    s = math.sqrt(kappa)
    return math.ceil(math.log(2.0 / eps) / math.log((s + 1.0) / (s - 1.0)))


def tuned_ssor_omega(n: int) -> float:
    """SSOR 前処理の緩和係数 ω = 2 / (1 + 2 sin(πh)) を返す（実験で選んだ値）.

    Args:
        n: 1 方向の内部の格子点の数。

    Returns:
        緩和係数。
    """
    h = 1.0 / (n + 1)
    return float(2.0 / (1.0 + 2.0 * np.sin(np.pi * h)))


def condition_experiment(ns: tuple[int, ...] = (8, 16, 32, 64, 128), sd_max_n: int = 64) -> list[ConditionRow]:
    """格子を細かくしながら各手法の反復回数を数える.

    Args:
        ns: 調べる格子の大きさ（1 方向の内部の格子点の数）。
        sd_max_n: 最急降下法を調べる最大の n（反復回数が多いため）。

    Returns:
        格子ごとの結果のリスト。
    """
    rows: list[ConditionRow] = []
    for n in ns:
        A = poisson_matrix_2d(n)
        b, _ = poisson_rhs_2d(n)
        kappa = poisson_condition_number(n)
        sd = len(steepest_descent(A, b, rtol=RTOL).residuals) - 1 if n <= sd_max_n else -1
        cg = len(conjugate_gradient(A, b, rtol=RTOL).residuals) - 1
        ssor1 = len(conjugate_gradient(A, b, rtol=RTOL, M_inv=ssor_preconditioner(A, 1.0)).residuals) - 1
        M_inv = ssor_preconditioner(A, tuned_ssor_omega(n))
        ssor_tuned = len(conjugate_gradient(A, b, rtol=RTOL, M_inv=M_inv).residuals) - 1
        rows.append(ConditionRow(n, kappa, sd, cg, ssor1, ssor_tuned, cg_iteration_bound(kappa, RTOL)))
    return rows


def main() -> None:
    """条件数と反復回数の表を表示する."""
    rows = condition_experiment()
    print(f"停止条件: 相対残差 < {RTOL:.0e}")
    print(f"{'n':>4} {'κ(A)':>10} {'√κ':>7} {'最急降下':>8} {'CG':>6} {'上界の式':>8} "
          f"{'SSOR(1)':>8} {'SSOR(調整)':>10}")
    for r in rows:
        sd = f"{r.sd:8d}" if r.sd >= 0 else f"{'-':>8}"
        print(f"{r.n:4d} {r.kappa:10.1f} {math.sqrt(r.kappa):7.1f} {sd} {r.cg:6d} {r.bound:8d} "
              f"{r.ssor1:8d} {r.ssor_tuned:10d}")
    print()
    print("格子を 2 倍に細かくしたときの反復回数の比:")
    for r0, r1 in zip(rows, rows[1:]):
        print(f"  n = {r0.n:3d} → {r1.n:3d}: κ {r1.kappa / r0.kappa:5.2f} 倍、CG {r1.cg / r0.cg:5.2f} 倍、"
              f"SSOR(1) {r1.ssor1 / r0.ssor1:5.2f} 倍、SSOR(調整) {r1.ssor_tuned / r0.ssor_tuned:5.2f} 倍")


if __name__ == "__main__":
    main()
