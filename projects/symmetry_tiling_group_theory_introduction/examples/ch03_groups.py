"""第 3 章：有限集合と演算の組が群かどうかを、群の公理に従って調べる.

調べる例:

* 0〜5 の整数と 6 を法とする足し算（ℤ/6ℤ）
* 1〜6 の整数と 7 を法とする掛け算
* 0〜5 の整数と 6 を法とする掛け算（群にならない）
* 3 文字の置換と合成（対称群 S3。可換ではない）

実行すると、それぞれの例について結果を表示する。
"""

from collections.abc import Callable, Sequence
from itertools import permutations, product
from typing import TypeVar

T = TypeVar("T")


def check_group(elements: Sequence[T], op: Callable[[T, T], T]) -> tuple[bool, str]:
    """集合 elements と演算 op の組が群かどうかを調べ、(結果, 理由) を返す.

    群の公理（演算で閉じていること、結合法則、単位元の存在、逆元の存在）を、
    すべての元の組み合わせについて順に確かめる。
    """
    members = set(elements)
    # 演算で閉じているか：どの 2 つの元の積も集合に含まれるか
    for a, b in product(elements, repeat=2):
        if op(a, b) not in members:
            return False, f"閉じていない（{a} と {b} の積 {op(a, b)} が集合の外）"
    # 結合法則：(ab)c = a(bc)
    for a, b, c in product(elements, repeat=3):
        if op(op(a, b), c) != op(a, op(b, c)):
            return False, f"結合法則が成り立たない（a={a}, b={b}, c={c}）"
    # 単位元：すべての a について ea = ae = a となる e
    identities = [e for e in elements if all(op(e, a) == a and op(a, e) == a for a in elements)]
    if not identities:
        return False, "単位元がない"
    e = identities[0]
    # 逆元：各 a について ab = ba = e となる b
    for a in elements:
        if not any(op(a, b) == e and op(b, a) == e for b in elements):
            return False, f"{a} の逆元がない"
    return True, f"群である（単位元は {e}）"


def is_commutative(elements: Sequence[T], op: Callable[[T, T], T]) -> bool:
    """すべての元の組で ab = ba が成り立つかどうかを返す."""
    return all(op(a, b) == op(b, a) for a, b in product(elements, repeat=2))


Perm = tuple[int, ...]


def compose_perm(p: Perm, q: Perm) -> Perm:
    """置換の合成 p ∘ q を返す（q を先に作用させる）. 置換 p は i を p[i] に移す."""
    return tuple(p[q[i]] for i in range(len(p)))


def main() -> None:
    """いくつかの例について、群かどうかと可換かどうかを表示する."""
    examples: list[tuple[str, list[int], Callable[[int, int], int]]] = [
        ("Z/6Z（6 を法とする足し算）", list(range(6)), lambda a, b: (a + b) % 6),
        ("1〜6 と 7 を法とする掛け算", list(range(1, 7)), lambda a, b: (a * b) % 7),
        ("0〜5 と 6 を法とする掛け算", list(range(6)), lambda a, b: (a * b) % 6),
        ("1〜5 と 6 を法とする掛け算", list(range(1, 6)), lambda a, b: (a * b) % 6),
    ]
    for name, elements, op in examples:
        ok, reason = check_group(elements, op)
        extra = f"、可換: {is_commutative(elements, op)}" if ok else ""
        print(f"{name}: {reason}{extra}")

    s3 = list(permutations(range(3)))
    ok, reason = check_group(s3, compose_perm)
    print(f"S3（3 文字の置換と合成）: {reason}、可換: {is_commutative(s3, compose_perm)}")
    p, q = (1, 0, 2), (0, 2, 1)
    print(f"  p = {p}, q = {q} のとき pq = {compose_perm(p, q)}, qp = {compose_perm(q, p)}")


if __name__ == "__main__":
    main()
