"""カルキン・ウィルフ列による正の有理数の列挙.

目的:
    正の有理数全体が自然数と 1 対 1 に対応する (可算である) ことを、具体的な列挙で確かめる。

方法:
    カルキン・ウィルフ列 x_1 = 1, x_{n+1} = 1 / (2 floor(x_n) - x_n + 1) を fractions.Fraction で計算する。
    この列には既約分数で表した正の有理数がちょうど 1 回ずつ現れる。
    有限の範囲 (分子・分母が N 以下の既約分数すべて) について、重複がなく、もれなく現れることを確認する。
    分子・分母が 8 以下の分数 p/q が列の第何項に現れるかを、平面上の格子点 (q, p) に書き込んだ図も描く。

実行方法:
    python ch06_enumerate_rationals.py          # 結果を表示し、図をウィンドウに表示する
    python ch06_enumerate_rationals.py --save   # 図を ch06_enumerate_rationals.png に保存する

関連する章:
    第 6 章 数学基礎論
"""

import math
from collections.abc import Iterator
from fractions import Fraction

import matplotlib.pyplot as plt

from plot_utils import parse_save_flag, show_or_save


def calkin_wilf() -> Iterator[Fraction]:
    """カルキン・ウィルフ列 1, 1/2, 2, 1/3, 3/2, 2/3, 3, ... を無限に生成する."""
    x = Fraction(1)
    while True:
        yield x
        x = 1 / (2 * math.floor(x) - x + 1)


def check_bijection(limit: int, terms: int) -> tuple[bool, bool, int]:
    """先頭 terms 項について (重複がないか, 分子・分母が limit 以下の既約分数がすべて現れたか, その最後の位置)."""
    seen: dict[Fraction, int] = {}
    no_duplicate = True
    for index, x in enumerate(calkin_wilf(), start=1):
        if index > terms:
            break
        if x in seen:
            no_duplicate = False
        seen[x] = index
    targets = [Fraction(p, q) for p in range(1, limit + 1) for q in range(1, limit + 1) if math.gcd(p, q) == 1]
    all_found = all(t in seen for t in targets)
    last_position = max(seen.get(t, 0) for t in targets)
    return no_duplicate, all_found, last_position


def main() -> None:
    save = parse_save_flag('カルキン・ウィルフ列で正の有理数を列挙する')
    generator = calkin_wilf()
    first = [next(generator) for _ in range(40)]
    print('カルキン・ウィルフ列の先頭 40 項:')
    for start in range(0, 40, 10):
        print('  ' + ', '.join(str(x) for x in first[start:start + 10]))

    limit = 10
    terms = 2 ** 11 - 1
    no_duplicate, all_found, last_position = check_bijection(limit, terms)
    print()
    print(f'先頭 {terms} 項に重複がない: {no_duplicate}')
    print(f'分子・分母が {limit} 以下の既約分数がすべて現れる: {all_found}（最後に現れるのは第 {last_position} 項）')

    size = 8
    position: dict[Fraction, int] = {}
    for index, x in enumerate(calkin_wilf(), start=1):
        if x.numerator <= size and x.denominator <= size:
            position[x] = index
        if len(position) == sum(1 for p in range(1, size + 1) for q in range(1, size + 1) if math.gcd(p, q) == 1):
            break
    fig, ax = plt.subplots(figsize=(7, 6.6))
    for p in range(1, size + 1):
        for q in range(1, size + 1):
            if math.gcd(p, q) == 1:
                ax.text(q, p, str(position[Fraction(p, q)]), ha='center', va='center', fontsize=10,
                        bbox={'boxstyle': 'round', 'facecolor': 'tab:blue', 'alpha': 0.15, 'edgecolor': 'none'})
            else:
                ax.text(q, p, '×', ha='center', va='center', fontsize=10, color='gray')
    ax.set_xlim(0.4, size + 0.6)
    ax.set_ylim(0.4, size + 0.6)
    ax.set_xticks(range(1, size + 1))
    ax.set_yticks(range(1, size + 1))
    ax.set_xlabel('分母 $q$')
    ax.set_ylabel('分子 $p$')
    ax.set_title('分数 $p/q$ がカルキン・ウィルフ列の第何項に現れるか\n（× は約分できる分数。同じ有理数がすでに現れている）', fontsize=11)
    ax.set_aspect('equal')
    ax.grid(alpha=0.3)
    fig.tight_layout()
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
