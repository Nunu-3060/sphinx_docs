"""差分商を使ってニュートン形式の補間多項式を作り、節点を追加する."""

from __future__ import annotations

import numpy as np
import numpy.typing as npt

Array = npt.NDArray[np.float64]


def divided_differences(xn: Array, yn: Array) -> Array:
    """差分商 f[x_0], f[x_0, x_1], ..., f[x_0, ..., x_n] を計算する.

    差分商の表を 1 列ずつ上書きしながら作る（計算量 O(n^2)）。

    Args:
        xn: 節点の配列（互いに異なる）。
        yn: 節点での関数値の配列。

    Returns:
        ニュートン形式の係数 c_k = f[x_0, ..., x_k] の配列。
    """
    c = yn.astype(np.float64).copy()
    n = len(xn)
    for j in range(1, n):
        # c[i] (i >= j) を j 階の差分商 f[x_{i-j}, ..., x_i] に置き換える
        c[j:] = (c[j:] - c[j - 1:-1]) / (xn[j:] - xn[:n - j])
    return c


def newton_eval(xn: Array, c: Array, x: Array) -> Array:
    """ニュートン形式の補間多項式をホーナー法と同じ入れ子の形で計算する.

    p(x) = c_0 + (x - x_0)(c_1 + (x - x_1)(c_2 + ...))

    Args:
        xn: 節点の配列。
        c: divided_differences で求めた係数。
        x: 値を求める点の配列。

    Returns:
        p(x) の配列。
    """
    p = np.full_like(x, c[-1])
    for k in range(len(c) - 2, -1, -1):
        p = c[k] + (x - xn[k]) * p
    return p


def main() -> None:
    """差分商の表を示し、節点を 1 つ追加したときに係数が 1 つ増えるだけであることを確かめる."""
    xn = np.array([0.0, 1.0, 2.0, 3.0])
    yn = np.array([1.0, 3.0, 2.0, 5.0])
    c = divided_differences(xn, yn)
    print("節点 x_k :", xn)
    print("関数値 y_k:", yn)
    print("ニュートン形式の係数 c_k = f[x_0, ..., x_k]:", np.array2string(c, precision=6))
    print("節点での p(x_k):", newton_eval(xn, c, xn))

    # 節点 (4, 4) を追加しても、それまでの係数は変わらない
    xn2 = np.append(xn, 4.0)
    yn2 = np.append(yn, 4.0)
    c2 = divided_differences(xn2, yn2)
    print("節点を追加した後の係数        :", np.array2string(c2, precision=6))
    print("新しい節点での p(x_k):", newton_eval(xn2, c2, xn2))

    # 単項式の係数（numpy.polyfit で補間したもの）と比べる
    coef = np.polyfit(xn, yn, 3)[::-1]
    print("単項式の係数 a_0, ..., a_3 (numpy.polyfit):", np.array2string(coef, precision=6))


if __name__ == "__main__":
    main()
