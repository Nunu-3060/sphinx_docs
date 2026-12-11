"""√2 の連分数展開と有理数近似.

目的:
    無理数 √2 を有理数でどこまでよく近似できるかを、連分数 [1; 2, 2, 2, ...] の近似分数で確かめる。
    あわせて、浮動小数点数 (float) が実数を正確には表せないことを確認する。

方法:
    近似分数 p/q を fractions.Fraction で正確に計算する (p_n = 2 p_{n-1} + p_{n-2} など)。
    誤差 |p/q - √2| を 1/q^2 と比べ、両対数グラフに描く。√2 との比較には p^2 - 2 q^2 = ±1 を使う。

実行方法:
    python ch05_continued_fraction.py          # 結果を表示し、図をウィンドウに表示する
    python ch05_continued_fraction.py --save   # 図を ch05_continued_fraction.png に保存する

関連する章:
    第 5 章 数の体系
"""

import math
from decimal import Decimal, getcontext
from fractions import Fraction

import matplotlib.pyplot as plt

from plot_utils import parse_save_flag, show_or_save


def sqrt2_convergents(count: int) -> list[Fraction]:
    """√2 = [1; 2, 2, 2, ...] の近似分数を count 個返す."""
    convergents: list[Fraction] = []
    p_prev, p = 1, 1  # p_{-1} = 1, p_0 = 1
    q_prev, q = 0, 1  # q_{-1} = 0, q_0 = 1
    convergents.append(Fraction(p, q))
    for _ in range(count - 1):
        p_prev, p = p, 2 * p + p_prev
        q_prev, q = q, 2 * q + q_prev
        convergents.append(Fraction(p, q))
    return convergents


def error_from_sqrt2(r: Fraction) -> Decimal:
    """|r - √2| を 60 桁の十進数で計算する."""
    getcontext().prec = 60
    return abs(Decimal(r.numerator) / Decimal(r.denominator) - Decimal(2).sqrt())


def show_float_limits() -> None:
    """float の丸め誤差の例を表示する."""
    print('--- float の限界 ---')
    print(f'0.1 + 0.2        = {0.1 + 0.2!r}')
    print(f'0.1 + 0.2 == 0.3 : {0.1 + 0.2 == 0.3}')
    print(f'math.sqrt(2)**2  = {math.sqrt(2) ** 2!r}')
    print(f'Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10) : '
          f'{Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10)}')
    print(f'Fraction(0.1)    = {Fraction(0.1)}  (float の 0.1 が実際に表す有理数)')


def main() -> None:
    save = parse_save_flag('√2 の連分数の近似分数と誤差を調べる')
    convergents = sqrt2_convergents(12)

    print('--- sqrt(2) の近似分数 p/q ---')
    print(f'{"n":>2} {"p/q":>14} {"p^2 - 2q^2":>10} {"|p/q - sqrt2|":>13} {"1/q^2":>12}')
    errors: list[float] = []
    bounds: list[float] = []
    denominators: list[int] = []
    for n, r in enumerate(convergents):
        p, q = r.numerator, r.denominator
        error = float(error_from_sqrt2(r))
        errors.append(error)
        bounds.append(1 / q ** 2)
        denominators.append(q)
        print(f'{n:>2} {f"{p}/{q}":>14} {p * p - 2 * q * q:>10} {error:>13.3e} {1 / q ** 2:>12.3e}')
    print()
    show_float_limits()

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.loglog(denominators, errors, 'o-', label=r'誤差 $|p/q - \sqrt{2}|$')
    ax.loglog(denominators, bounds, '--', color='gray', label=r'$1/q^2$')
    ax.set_xlabel('分母 $q$')
    ax.set_ylabel('誤差')
    ax.set_title(r'$\sqrt{2}$ の近似分数の誤差は $1/q^2$ 程度で減る')
    ax.grid(True, which='both', alpha=0.3)
    ax.legend()
    fig.tight_layout()
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
