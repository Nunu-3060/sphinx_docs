"""1 つの頂点のまわりに正多角形をすき間なく集める方法（頂点配置）を列挙する（第 11 章）.

正 n 角形の内角は (n - 2)π / n である。頂点のまわりに正 n1 角形、…、正 nk 角形を
集めて 1 周させるには、内角の和が 2π でなければならない。この条件を満たす
辺数の並び（頂点配置）を、回転と裏返しで同じになるものを除いてすべて求める。

さらに、奇数角形のまわりの辺の並びに着目した簡単な判定で、平面全体に
広げられない頂点配置をふるい落とす。
"""

import math
from fractions import Fraction
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

import plot_utils
from polytiles import polygon_on_edge

# 辺数の上限. 内角の和の条件から、3 角形と 42 角形の組み合わせ（3.7.42）が最大になる
MAX_SIDES = 42


def angle(n: int) -> Fraction:
    """正 n 角形の内角を、1 周（2π）を 1 とする分数で返す."""
    return Fraction(n - 2, 2 * n)


def canonical(seq: tuple[int, ...]) -> tuple[int, ...]:
    """巡回（回転）と逆順（裏返し）で移り合う並びの代表として、辞書順で最小のものを返す."""
    candidates = []
    for s in (seq, tuple(reversed(seq))):
        for k in range(len(s)):
            candidates.append(s[k:] + s[:k])
    return min(candidates)


def vertex_types() -> list[tuple[int, ...]]:
    """内角の和がちょうど 1 周になる頂点配置をすべて返す（回転・裏返しで同じものは 1 つにまとめる）.

    各内角は 60° 以上 180° 未満なので、頂点に集まる多角形は 3 枚以上 6 枚以下である。
    """
    found: set[tuple[int, ...]] = set()

    def extend(seq: tuple[int, ...], rest: Fraction, k: int) -> None:
        """並び seq に多角形を加えていく. rest は残りの角度、k は残りの枚数."""
        if k == 0:
            if rest == 0:
                found.add(canonical(seq))
            return
        for n in range(3, MAX_SIDES + 1):
            remaining = rest - angle(n)
            # 残りの k - 1 枚の内角は、それぞれ 1/6（60°）以上 1/2（180°）未満でなければならない
            if Fraction(k - 1, 6) <= remaining < Fraction(k - 1, 2) or (k == 1 and remaining == 0):
                extend(seq + (n,), remaining, k - 1)

    for k in range(3, 7):
        extend((), Fraction(1), k)
    return sorted(found, key=lambda s: (len(s), s))


def odd_polygon_test(seq: tuple[int, ...]) -> bool:
    """奇数角形のまわりの条件を満たすかどうかを返す（満たさなければ平面に広げられない）.

    頂点配置の中で正 n 角形の両隣にある多角形を a、b とすると、そのタイリングで正 n 角形の
    各頂点では、隣り合う 2 辺の向こう側に a と b が来る。正 n 角形の n 本の辺の向こう側の
    多角形を順に並べると、隣り合う 2 つは常に「頂点配置の中で n の両隣に現れる組」のどれかで
    なければならない。そのような長さ n の並びが 1 周して閉じられるかを調べる。
    """
    k = len(seq)
    for n in set(seq):
        pairs = {frozenset((seq[i - 1], seq[(i + 1) % k])) for i in range(k) if seq[i] == n}
        labels = sorted({x for p in pairs for x in p})
        index = {x: i for i, x in enumerate(labels)}
        adjacency = np.zeros((len(labels), len(labels)), dtype=np.int64)
        for p in pairs:
            members = list(p)
            x, y = members[0], members[-1]  # 同じ数の組（例えば 12 と 12）は自己ループになる
            adjacency[index[x], index[y]] = adjacency[index[y], index[x]] = 1
        # 隣接行列の n 乗の対角成分が正なら、長さ n の閉じた並びが存在する
        walks = np.linalg.matrix_power(adjacency, n)
        if np.trace(walks) == 0:
            return False
    return True


def name(seq: tuple[int, ...]) -> str:
    """頂点配置を '3.4.6.4' のような文字列にする."""
    return ".".join(str(n) for n in seq)


def draw_vertex_type(ax: Axes, seq: tuple[int, ...], ok: bool) -> None:
    """原点のまわりに、頂点配置 seq の正多角形を並べて描く（大きな多角形は一部だけ見える）."""
    direction = 0.0
    for i, n in enumerate(seq):
        p = (0.0, 0.0)
        q = (math.cos(direction), math.sin(direction))
        poly = polygon_on_edge(p, q, n)
        color = plot_utils.PALETTE[{3: 4, 4: 1, 6: 2, 8: 3, 12: 0}.get(n, 7)] if ok else "0.85"
        plot_utils.draw_polygon(ax, poly, facecolor=color, linewidth=0.6)
        direction += (n - 2) * math.pi / n
    plot_utils.setup_plane(ax, (-1.5, 1.5), (-1.5, 1.5))
    ax.set_title(name(seq), fontsize=9, color="black" if ok else "0.4")


def create_vertex_types_figure() -> Figure:
    """21 通りの頂点配置を並べた図を作る（平面に広げられないものは灰色）."""
    types = vertex_types()
    fig, axes = plt.subplots(3, 7, figsize=(10.5, 5.0))
    for ax, seq in zip(axes.ravel(), types):
        draw_vertex_type(ax, seq, odd_polygon_test(seq))
    return fig


def create_odd_polygon_figure() -> Figure:
    """3.7.42 の正三角形のまわりで、隣の多角形を決めていくと矛盾することを示す図を作る."""
    fig, ax = plt.subplots(figsize=(4.0, 3.6))
    tri = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, math.sqrt(3.0) / 2.0]])
    plot_utils.draw_polygon(ax, tri, facecolor=plot_utils.PALETTE[0])
    labels = ["7", "42", "?"]
    colors = ["black", "black", plot_utils.PALETTE[5]]
    for i in range(3):
        p, q = tri[i], tri[(i + 1) % 3]
        mid = (p + q) / 2.0
        normal = np.array([q[1] - p[1], p[0] - q[0]])  # 外向きの法線
        pos = mid + 0.22 * normal / np.linalg.norm(normal)
        ax.text(pos[0], pos[1], labels[i], ha="center", va="center", fontsize=13, color=colors[i])
    ax.text(0.5, -0.55, "辺の向こう側は 7 と 42 が交互でなければならないが、\n3 辺では交互に並べられない",
            ha="center", va="center", fontsize=9)
    plot_utils.setup_plane(ax, (-0.6, 1.6), (-0.8, 1.15))
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を作る."""
    plot_utils.save_figure(create_vertex_types_figure(), images / "ch11_vertex_types.svg")
    plot_utils.save_figure(create_odd_polygon_figure(), images / "ch11_odd_polygon.svg")


def main() -> None:
    """頂点配置を列挙し、奇数角形の判定の結果とともに表示する."""
    types = vertex_types()
    multisets = {tuple(sorted(t)) for t in types}
    print(f"辺数の組み合わせ: {len(multisets)} 通り、頂点配置（並び順を区別）: {len(types)} 通り")
    passed = []
    for seq in types:
        ok = odd_polygon_test(seq)
        if ok:
            passed.append(seq)
        print(f"{name(seq):12s} {'○' if ok else '×（奇数角形のまわりが閉じない）'}")
    print(f"判定を通過した頂点配置: {len(passed)} 通り")
    plot_utils.setup_font()
    create_vertex_types_figure()
    plt.show()


if __name__ == "__main__":
    main()
