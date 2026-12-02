"""LU 分解・前進代入と後退代入・トーマス法の浮動小数点演算の回数を数え、理論式と比べる."""

from __future__ import annotations


def lu_flops(n: int) -> int:
    """n x n 行列の LU 分解（ガウスの消去法の前進消去）の演算回数を数える.

    第 k 段では、k 行目より下の n-k-1 行それぞれについて、
    乗数の計算（除算 1 回）と、長さ n-k-1 の行の更新（乗算と減算を n-k-1 回ずつ）を行う。

    Args:
        n: 行列の大きさ。

    Returns:
        加減乗除の回数の合計。
    """
    count = 0
    for k in range(n - 1):
        m = n - k - 1
        count += m * (1 + 2 * m)
    return count


def substitution_flops(n: int) -> int:
    """前進代入（単位下三角）と後退代入を 1 回ずつ行うときの演算回数を数える.

    Args:
        n: 行列の大きさ。

    Returns:
        加減乗除の回数の合計。
    """
    forward = sum(2 * i for i in range(n))  # y_i = b_i - Σ_{j<i} l_ij y_j
    backward = sum(2 * (n - 1 - i) + 1 for i in range(n))  # x_i = (y_i - Σ_{j>i} u_ij x_j) / u_ii
    return forward + backward


def thomas_flops(n: int) -> int:
    """トーマス法（thomas.py の実装）の演算回数を数える.

    Args:
        n: 未知数の数。

    Returns:
        加減乗除の回数の合計。
    """
    # 第 0 行: cp[0] と dp[0] の除算 2 回
    # 第 1 〜 n-2 行: denom（乗算・減算 2 回）、cp（除算 1 回）、dp（乗算・減算・除算 3 回）の 6 回
    # 第 n-1 行: cp が無いので 5 回
    # 後退代入: x_i = dp_i - cp_i x_{i+1} を n-1 回（乗算・減算 2 回ずつ）
    return 2 + 6 * (n - 2) + 5 + 2 * (n - 1)


def main() -> None:
    """行列の大きさを変えて演算回数を数え、理論式との比を表示する."""
    print("     n      LU 分解    2n^3/3 との比   前進・後退代入   2n^2 との比   トーマス法   8n との比")
    for n in (10, 100, 1000, 10000):
        lu = lu_flops(n)
        sub = substitution_flops(n)
        th = thomas_flops(n)
        print(
            f"{n:6d}  {lu:12.4e}   {lu / (2 * n**3 / 3):.4f}       {sub:12.4e}   {sub / (2 * n**2):.4f}"
            f"     {th:9d}    {th / (8 * n):.4f}"
        )


if __name__ == "__main__":
    main()
