"""数え上げの答えを、総当たりの列挙と公式の 2 通りで求めて一致を確かめる.

目的:
    組合せ論の公式 (二項係数、カタラン数、完全順列の数) が正しいことを、
    小さな n についてコンピューターで実際に数えて確かめる。

方法:
    1. itertools で対象をすべて列挙して数える (総当たり)。
    2. 漸化式や閉じた式 (math.comb など) で計算する。
    3. 両者が一致することを確認する。完全順列の数は n!/e との比較も行う。

実行方法:
    python ch16_counting.py

関連する章:
    第 16 章 離散数学と組合せ論
"""

import itertools
import math


def count_subsets_brute(n: int, k: int) -> int:
    """{0, 1, ..., n-1} の k 要素部分集合を列挙して数える."""
    return sum(1 for _ in itertools.combinations(range(n), k))


def is_balanced(seq: tuple[str, ...]) -> bool:
    """括弧の列が正しく対応しているかを判定する."""
    depth = 0
    for ch in seq:
        depth += 1 if ch == '(' else -1
        if depth < 0:
            return False
    return depth == 0


def count_balanced_brute(n: int) -> int:
    """n 組の括弧の並べ方 2^(2n) 通りをすべて調べ、正しいものを数える."""
    return sum(1 for seq in itertools.product('()', repeat=2 * n) if is_balanced(seq))


def catalan_recurrence(n_max: int) -> list[int]:
    """漸化式 C_0 = 1, C_{n+1} = sum_{i=0}^{n} C_i C_{n-i} でカタラン数を求める."""
    c = [1]
    for n in range(n_max):
        c.append(sum(c[i] * c[n - i] for i in range(n + 1)))
    return c


def catalan_closed(n: int) -> int:
    """閉じた式 C_n = binom(2n, n) / (n + 1) でカタラン数を求める."""
    return math.comb(2 * n, n) // (n + 1)


def count_derangements_brute(n: int) -> int:
    """n 個の順列をすべて調べ、どの要素も元の位置にないもの (完全順列) を数える."""
    return sum(1 for p in itertools.permutations(range(n)) if all(p[i] != i for i in range(n)))


def derangements_inclusion_exclusion(n: int) -> int:
    """包除原理による式 D_n = sum_{k=0}^{n} (-1)^k n!/k! で完全順列の数を求める."""
    return sum((-1) ** k * math.factorial(n) // math.factorial(k) for k in range(n + 1))


def main() -> None:
    """3 種類の数え上げについて、総当たりと公式の結果を表にして表示する."""
    print('binomial coefficients C(n, k): brute force vs math.comb')
    for n in range(1, 9):
        row = [count_subsets_brute(n, k) for k in range(n + 1)]
        assert row == [math.comb(n, k) for k in range(n + 1)]
        assert sum(row) == 2 ** n  # 二項定理で x = y = 1 とした式
        print(f'  n={n}: {row}')

    print('Catalan numbers: brute force / recurrence / closed form')
    rec = catalan_recurrence(10)
    for n in range(1, 11):
        brute = count_balanced_brute(n)
        assert brute == rec[n] == catalan_closed(n)
        print(f'  n={n:2d}: {brute:5d} {rec[n]:5d} {catalan_closed(n):5d}')

    print('derangements D_n: brute force / inclusion-exclusion / n!/e')
    for n in range(1, 10):
        brute = count_derangements_brute(n)
        formula = derangements_inclusion_exclusion(n)
        approx = math.factorial(n) / math.e
        assert brute == formula == round(approx)
        print(f'  n={n}: {brute:6d} {formula:6d} {approx:11.3f}  D_n/n! = {brute / math.factorial(n):.6f}')
    print(f'  1/e = {1 / math.e:.6f}')


if __name__ == '__main__':
    main()
