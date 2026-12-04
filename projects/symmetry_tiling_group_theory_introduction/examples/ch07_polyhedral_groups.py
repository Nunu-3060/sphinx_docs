"""正多面体の回転の群を求め、元の個数と回転の種類を数える（第 7 章）.

空間の回転を 3 行 3 列の直交行列で表し、2 つの回転を生成元として、それらが
生成する有限群の元をすべて求める（第 3 章の generate_group と同じ幅優先探索）。

* 正四面体の回転の群：位数 12（4 つの頂点の偶置換全体、交代群 A_4 と同型）
* 立方体（正八面体）の回転の群：位数 24（4 本の対角線の置換全体、対称群 S_4 と同型）
* 正二十面体（正十二面体）の回転の群：位数 60（交代群 A_5 と同型）
"""

import math
from collections import Counter
from itertools import product

import numpy as np
from numpy.typing import NDArray

import perm

Matrix3 = NDArray[np.float64]
GOLDEN = (1.0 + math.sqrt(5.0)) / 2.0  # 黄金比


def axis_rotation(axis: tuple[float, float, float], angle: float) -> Matrix3:
    """単位ベクトルに直した軸 axis のまわりに角度 angle だけ回す回転行列を返す（ロドリゲスの公式）."""
    k = np.asarray(axis, dtype=float)
    k = k / np.linalg.norm(k)
    cross = np.array([[0.0, -k[2], k[1]], [k[2], 0.0, -k[0]], [-k[1], k[0], 0.0]])
    result: Matrix3 = np.eye(3) + math.sin(angle) * cross + (1.0 - math.cos(angle)) * (cross @ cross)
    return result


def generate(generators: list[Matrix3]) -> list[Matrix3]:
    """回転行列の生成元から、それらが生成する有限群の元をすべて求める."""
    def key(m: Matrix3) -> tuple[float, ...]:
        return tuple(float(x) + 0.0 for x in np.round(m.ravel(), 6))

    elements = [np.eye(3)]
    seen = {key(elements[0])}
    frontier = list(elements)
    while frontier:
        next_frontier = []
        for g in frontier:
            for s in generators:
                h = g @ s
                if key(h) not in seen:
                    seen.add(key(h))
                    elements.append(h)
                    next_frontier.append(h)
        frontier = next_frontier
    return elements


def rotation_order(m: Matrix3) -> int:
    """回転 m の位数（何回で恒等変換に戻るか）を返す."""
    power = m.copy()
    for n in range(1, 100):
        if np.allclose(power, np.eye(3), atol=1e-7):
            return n
        power = power @ m
    raise ValueError("位数が大きすぎる")


def vertex_permutation(m: Matrix3, vertices: NDArray[np.float64]) -> perm.Perm:
    """回転 m が頂点の一覧 vertices をどう並べ替えるかを置換で返す."""
    moved = vertices @ m.T
    return tuple(int(np.argmin(np.linalg.norm(vertices - p, axis=1))) for p in moved)


def report(name: str, group: list[Matrix3]) -> None:
    """群の位数と、位数ごとの元の個数を表示する."""
    counts = Counter(rotation_order(g) for g in group)
    detail = "、".join(f"位数 {k} の元 {counts[k]} 個" for k in sorted(counts))
    print(f"{name}: 位数 {len(group)}（{detail}）")


def main() -> None:
    """3 種類の回転の群を求め、それぞれの性質を表示する."""
    # 正四面体：頂点 (1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)
    tetra_vertices = np.array([[1.0, 1.0, 1.0], [1.0, -1.0, -1.0], [-1.0, 1.0, -1.0], [-1.0, -1.0, 1.0]])
    tetra = generate([axis_rotation((1.0, 1.0, 1.0), 2.0 * math.pi / 3.0),
                      axis_rotation((0.0, 0.0, 1.0), math.pi)])
    report("正四面体の回転の群", tetra)
    perms = {vertex_permutation(g, tetra_vertices) for g in tetra}
    print(f"  頂点の置換は {len(perms)} 通りで、すべて偶置換か: {all(perm.sign(p) == 1 for p in perms)}")

    # 立方体：頂点 (±1, ±1, ±1)。4 本の対角線を、一方の端の頂点 (1, ±1, ±1) で代表させる
    cube = generate([axis_rotation((0.0, 0.0, 1.0), math.pi / 2.0),
                     axis_rotation((1.0, 1.0, 1.0), 2.0 * math.pi / 3.0)])
    report("立方体の回転の群", cube)
    diagonals = np.array([[1.0, 1.0, 1.0], [1.0, -1.0, 1.0], [1.0, 1.0, -1.0], [1.0, -1.0, -1.0]])
    both_ends = np.vstack([diagonals, -diagonals])
    diagonal_perms = {tuple(i % 4 for i in vertex_permutation(g, both_ends)[:4]) for g in cube}
    print(f"  4 本の対角線の置換は {len(diagonal_perms)} 通り（S_4 の位数 24 と一致するか: {len(diagonal_perms) == 24}）")

    # 正二十面体：頂点 (0, ±1, ±φ) とその座標を巡回させたもの
    icosa_vertices = np.array([v for a, b in product((1.0, -1.0), repeat=2)
                               for v in ([0.0, a, b * GOLDEN], [a, b * GOLDEN, 0.0], [b * GOLDEN, 0.0, a])])
    icosa = generate([axis_rotation((0.0, 1.0, GOLDEN), 2.0 * math.pi / 5.0),
                      axis_rotation((1.0, 1.0, 1.0), 2.0 * math.pi / 3.0)])
    report("正二十面体の回転の群", icosa)
    preserved = all(len(set(vertex_permutation(g, icosa_vertices))) == len(icosa_vertices)
                    and np.allclose(icosa_vertices[list(vertex_permutation(g, icosa_vertices))], icosa_vertices @ g.T)
                    for g in icosa)
    print(f"  すべての元が 12 個の頂点の集合を保つか: {preserved}")


if __name__ == "__main__":
    main()
