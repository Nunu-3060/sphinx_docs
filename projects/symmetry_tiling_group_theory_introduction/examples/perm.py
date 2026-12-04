"""置換（有限集合 {0, 1, ..., n-1} の並べ替え）を扱う補助モジュール.

置換 p をタプル (p[0], p[1], ..., p[n-1]) で表す。p[i] は i の移り先である。
本書の約束に合わせ、合成 compose(p, q) = p ∘ q は q を先に作用させる。

* identity()            恒等置換
* compose()             置換の合成
* inverse()             逆置換
* cycles()              巡回置換の積への分解
* cycle_notation()      巡回置換の記法の文字列（1 から数える）
* sign()                置換の符号（偶置換なら +1、奇置換なら -1）
* generate()            生成元から、それらが生成する置換群の元をすべて求める
* symmetric_group()     対称群 S_n の元をすべて求める
"""

import itertools
from collections.abc import Sequence

Perm = tuple[int, ...]


def identity(n: int) -> Perm:
    """n 文字の恒等置換を返す."""
    return tuple(range(n))


def compose(p: Perm, q: Perm) -> Perm:
    """置換の合成 p ∘ q を返す（q を先に作用させ、次に p を作用させる）."""
    return tuple(p[q[i]] for i in range(len(q)))


def inverse(p: Perm) -> Perm:
    """逆置換を返す."""
    result = [0] * len(p)
    for i, j in enumerate(p):
        result[j] = i
    return tuple(result)


def cycles(p: Perm) -> list[tuple[int, ...]]:
    """置換を、共通の文字を持たない巡回置換の積に分解して返す（長さ 1 の巡回も含む）."""
    seen: set[int] = set()
    result: list[tuple[int, ...]] = []
    for start in range(len(p)):
        if start in seen:
            continue
        cycle = [start]
        seen.add(start)
        j = p[start]
        while j != start:
            cycle.append(j)
            seen.add(j)
            j = p[j]
        result.append(tuple(cycle))
    return result


def cycle_notation(p: Perm) -> str:
    """置換を巡回置換の記法で表した文字列を返す. 文字は 1 から数え、長さ 1 の巡回は省く."""
    parts = ["(" + " ".join(str(i + 1) for i in c) + ")" for c in cycles(p) if len(c) > 1]
    return "".join(parts) if parts else "e"


def sign(p: Perm) -> int:
    """置換の符号を返す. 長さ k の巡回置換は k - 1 個の互換の積なので、その合計の偶奇で決まる."""
    transpositions = sum(len(c) - 1 for c in cycles(p))
    return 1 if transpositions % 2 == 0 else -1


def generate(generators: Sequence[Perm]) -> list[Perm]:
    """生成元 generators から、それらが生成する置換群の元をすべて求めて返す（先頭は恒等置換）."""
    e = identity(len(generators[0]))
    elements = [e]
    seen = {e}
    frontier = [e]
    while frontier:
        next_frontier: list[Perm] = []
        for g in frontier:
            for s in generators:
                h = compose(g, s)
                if h not in seen:
                    seen.add(h)
                    elements.append(h)
                    next_frontier.append(h)
        frontier = next_frontier
    return elements


def symmetric_group(n: int) -> list[Perm]:
    """対称群 S_n の元（n 文字の置換すべて）を返す."""
    return [tuple(p) for p in itertools.permutations(range(n))]
