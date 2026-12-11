"""sin x のテイラー多項式で関数を近似する.

目的:
    テイラー多項式の次数を上げると、関数をより広い範囲でよく近似できることを確かめる。
    また、x = 1 での誤差を、テイラーの定理による剰余の評価 |x|^(n+1) / (n+1)! と比べる。
方法:
    sin x の 0 のまわりのテイラー多項式 (マクローリン多項式) を 1, 3, 5, 7, 9 次まで計算して重ねて描き、
    x = 1 での実際の誤差と剰余の上界を表にして出力する。
実行方法:
    python ch12_taylor.py          # 図をウィンドウに表示する
    python ch12_taylor.py --save   # 図を ch12_taylor.png に保存する
関連する章:
    第 12 章 微分積分と実解析 (級数とテイラー展開)
"""

import math

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

from plot_utils import parse_save_flag, show_or_save

FloatArray = npt.NDArray[np.float64]


def taylor_sin(x: FloatArray, degree: int) -> FloatArray:
    """sin x の 0 のまわりの degree 次テイラー多項式の値を返す."""
    result = np.zeros_like(x)
    for k in range(degree // 2 + 1):
        n = 2 * k + 1
        if n > degree:
            break
        result += (-1) ** k * x ** n / math.factorial(n)
    return result


def remainder_bound(x: float, degree: int) -> float:
    """テイラーの定理による剰余の上界 |x|^(n+1) / (n+1)! を返す (sin の導関数は絶対値 1 以下)."""
    return abs(x) ** (degree + 1) / math.factorial(degree + 1)


def main() -> None:
    save = parse_save_flag('sin x のテイラー多項式を描く')
    degrees = [1, 3, 5, 7, 9]

    x0 = 1.0
    print(f'x = {x0} での誤差 (sin 1 = {math.sin(x0):.15f})')
    print('n: 次数、approx: 近似値、error: 実際の誤差、bound: 剰余の上界 1/(n+1)!')
    print(f'{"n":>3} {"approx":>18} {"error":>10} {"bound":>10}')
    for n in degrees:
        approx = float(taylor_sin(np.array([x0]), n)[0])
        error = abs(math.sin(x0) - approx)
        print(f'{n:>3} {approx:>18.15f} {error:>10.3e} {remainder_bound(x0, n):>10.3e}')

    x = np.linspace(-2 * np.pi, 2 * np.pi, 600)
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.plot(x, np.sin(x), color='black', lw=3, label=r'$\sin x$')
    for n in degrees:
        ax.plot(x, taylor_sin(x, n), lw=1.5, label=f'{n} 次')
    ax.set_ylim(-2.5, 2.5)
    ax.axhline(0, color='gray', lw=0.5)
    ax.set_xlabel('$x$')
    ax.set_title(r'$\sin x$ のテイラー多項式（次数を上げると近似できる範囲が広がる）')
    ax.legend(loc='upper left', bbox_to_anchor=(1.01, 1.0))
    fig.tight_layout()
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
