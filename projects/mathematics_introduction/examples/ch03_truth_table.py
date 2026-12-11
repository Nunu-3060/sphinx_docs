"""命題論理の式の真理値表を作り、論理法則を確かめる.

目的:
    ド・モルガンの法則、対偶の同値性、「p ⇒ q と q ⇒ p は同値でない」ことを、
    真理値表の総当たりで確かめる。

方法:
    命題論理の式を「真理値を受け取り真理値を返す Python の関数」として表す。
    itertools.product で変数への真理値の割り当てをすべて作り、2 つの式の値が
    すべての割り当てで一致するか（同値か）を調べる。

実行方法:
    python ch03_truth_table.py

関連する章:
    第 3 章 数学の言葉と証明
"""

from collections.abc import Callable
from itertools import product

Formula = Callable[..., bool]


def implies(p: bool, q: bool) -> bool:
    """「p ならば q」の真理値を返す（p が真で q が偽のときだけ偽）."""
    return (not p) or q


def truth_table(formula: Formula, n_vars: int) -> list[tuple[tuple[bool, ...], bool]]:
    """n_vars 個の変数への真理値の割り当てすべてについて、式の値を求める."""
    return [(values, formula(*values)) for values in product([True, False], repeat=n_vars)]


def print_table(name: str, formula: Formula, var_names: str) -> None:
    """真理値表を表示する（T は真、F は偽）."""
    print(f'{" ".join(var_names)} | {name}')
    for values, result in truth_table(formula, len(var_names)):
        row = ' '.join('T' if v else 'F' for v in values)
        print(f'{row} | {"T" if result else "F"}')
    print()


def equivalent(f: Formula, g: Formula, n_vars: int) -> bool:
    """2 つの式がすべての割り当てで同じ値をとる（論理的に同値である）かを返す."""
    return all(f(*values) == g(*values) for values in product([True, False], repeat=n_vars))


def counterexamples(f: Formula, g: Formula, n_vars: int) -> list[tuple[bool, ...]]:
    """2 つの式の値が食い違う割り当てを返す."""
    return [values for values in product([True, False], repeat=n_vars) if f(*values) != g(*values)]


def main() -> None:
    """真理値表を表示し、3 つの性質を確かめる."""
    print_table('p => q', implies, 'pq')

    checks: list[tuple[str, Formula, Formula]] = [
        ('not (p and q)  ==  (not p) or (not q)',
         lambda p, q: not (p and q), lambda p, q: (not p) or (not q)),
        ('not (p or q)   ==  (not p) and (not q)',
         lambda p, q: not (p or q), lambda p, q: (not p) and (not q)),
        ('p => q         ==  (not q) => (not p)',
         lambda p, q: implies(p, q), lambda p, q: implies(not q, not p)),
        ('p => q         ==  q => p',
         lambda p, q: implies(p, q), lambda p, q: implies(q, p)),
    ]
    for label, f, g in checks:
        ok = equivalent(f, g, 2)
        print(f'{label} : {"equivalent" if ok else "NOT equivalent"}')
        for p, q in counterexamples(f, g, 2):
            print(f'    counterexample: p={p}, q={q}')


if __name__ == '__main__':
    main()
