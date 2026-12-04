"""第 17 章：対称性の応用（分子の対称性、ルービックキューブの群、対称性の破れ、セルオートマトン）.

* ルービックキューブの 54 枚のステッカーを、位置と向きを表す整数ベクトルの組で表し、
  面の回転を置換として求める。置換の合成と位数を計算する。
* 1 次元セルオートマトン（エレメンタリー・セルオートマトン）の規則と、その鏡像の規則を比べる。

実行すると、ルービックキューブの手順の位数とセルオートマトンの規則の鏡像を表示し、
図を画面に表示する。
"""

import math
from collections.abc import Callable
from functools import reduce
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Circle
from numpy.typing import NDArray

import plot_utils
import symmetry as sym

# ---------------------------------------------------------------- ルービックキューブ

Sticker = tuple[tuple[int, int, int], tuple[int, int, int]]
Perm = tuple[int, ...]


def cube_stickers() -> list[Sticker]:
    """54 枚のステッカーを (小立方体の位置, 面の外向きの法線) の組で返す.

    小立方体の位置は各座標が -1, 0, 1 の整数ベクトルで、座標が ±1 の向きに
    ステッカーが貼られている。
    """
    stickers: list[Sticker] = []
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            for z in (-1, 0, 1):
                p = (x, y, z)
                for axis in range(3):
                    if p[axis] != 0:
                        n = [0, 0, 0]
                        n[axis] = p[axis]
                        stickers.append((p, (n[0], n[1], n[2])))
    return stickers


STICKERS = cube_stickers()
INDEX = {s: i for i, s in enumerate(STICKERS)}

# 各面について、回転させる層を選ぶ座標軸と値、回転軸（面の外向きの法線）
FACES = {"R": (0, 1), "L": (0, -1), "U": (2, 1), "D": (2, -1), "F": (1, -1), "B": (1, 1)}


def quarter_turn(axis: int, sign: int) -> NDArray[np.int64]:
    """面の外側から見て時計回りに 90° 回す回転行列（整数）を返す."""
    # 法線ベクトルのまわりに -90°（外から見て時計回り）回す
    c, s = 0, -sign
    i, j = [(1, 2), (2, 0), (0, 1)][axis]
    m = np.eye(3, dtype=np.int64)
    m[i, i], m[i, j], m[j, i], m[j, j] = c, -s, s, c
    return m


def face_move(name: str) -> Perm:
    """面の回転（R, L, U, D, F, B のいずれか）を、ステッカーの番号の置換として返す.

    ステッカーの場所に STICKERS の番号を付け、置換 p は「場所 i にあったステッカーが
    場所 p[i] へ移る」ことを表す。
    """
    axis, value = FACES[name]
    m = quarter_turn(axis, value)
    result = list(range(len(STICKERS)))
    for i, (p, n) in enumerate(STICKERS):
        if p[axis] == value:
            q = tuple(int(v) for v in m @ np.array(p))
            k = tuple(int(v) for v in m @ np.array(n))
            result[i] = INDEX[((q[0], q[1], q[2]), (k[0], k[1], k[2]))]
    return tuple(result)


def then(p: Perm, q: Perm) -> Perm:
    """置換 p を行ってから置換 q を行う置換を返す（場所 i → p[i] → q[p[i]]）."""
    return tuple(q[p[i]] for i in range(len(p)))


def perm_order(p: Perm) -> int:
    """置換の位数（巡回置換の長さの最小公倍数）を返す."""
    seen = [False] * len(p)
    lengths = []
    for start in range(len(p)):
        if seen[start]:
            continue
        length, i = 0, start
        while not seen[i]:
            seen[i] = True
            i = p[i]
            length += 1
        lengths.append(length)
    return reduce(math.lcm, lengths, 1)


def sequence(moves: str) -> Perm:
    """空白区切りの手順（例 "R U R' U'"）を 1 つの置換にまとめる. ' は逆回転を表す."""
    result: Perm = tuple(range(len(STICKERS)))
    for token in moves.split():
        move = face_move(token[0])
        times = 3 if token.endswith("'") else (2 if token.endswith("2") else 1)
        for _ in range(times):
            result = then(result, move)
    return result


# ---------------------------------------------------------------- セルオートマトン

def mirror_rule(rule: int) -> int:
    """エレメンタリー・セルオートマトンの規則番号 rule の鏡像（左右を入れ替えた規則）を返す."""
    result = 0
    for pattern in range(8):
        left, center, right = (pattern >> 2) & 1, (pattern >> 1) & 1, pattern & 1
        mirrored = (right << 2) | (center << 1) | left
        if (rule >> mirrored) & 1:
            result |= 1 << pattern
    return result


def complement_rule(rule: int) -> int:
    """規則 rule の 0 と 1 を入れ替えた規則（入力と出力の両方を反転した規則）を返す."""
    result = 0
    for pattern in range(8):
        if not (rule >> (7 - pattern)) & 1:
            result |= 1 << pattern
    return result


def count_rule_classes() -> tuple[int, int]:
    """鏡像と 0/1 の反転で移り合う規則を同じとみなしたときの、規則の種類の数を 2 通りに求める.

    1 つ目は 256 個の規則を実際に分類した数、2 つ目はバーンサイドの補題
    （軌道の数 = 各変換で動かない規則の数の平均）で求めた数である。
    """
    def identity(rule: int) -> int:
        return rule

    def both(rule: int) -> int:
        return mirror_rule(complement_rule(rule))

    transforms: list[Callable[[int], int]] = [identity, mirror_rule, complement_rule, both]
    classes = {min(t(rule) for t in transforms) for rule in range(256)}
    fixed = [sum(1 for rule in range(256) if t(rule) == rule) for t in transforms]
    return len(classes), sum(fixed) // len(transforms)


def run_automaton(rule: int, width: int = 101, steps: int = 50) -> NDArray[np.int64]:
    """中央の 1 セルだけが 1 の状態から、規則 rule で steps 段だけ更新した履歴を返す（周期境界）."""
    state = np.zeros(width, dtype=np.int64)
    state[width // 2] = 1
    history = [state]
    for _ in range(steps):
        pattern = 4 * np.roll(state, 1) + 2 * state + np.roll(state, -1)
        state = (rule >> pattern) & 1
        history.append(state)
    return np.array(history)


def create_automaton_figure() -> Figure:
    """規則 30、その鏡像の規則 86、左右対称な規則 90 の時間発展を並べた図を作る."""
    fig, axes = plt.subplots(1, 3, figsize=(10.0, 2.9))
    for ax, rule in zip(axes, (30, mirror_rule(30), 90)):
        ax.imshow(run_automaton(rule), cmap="Greys", interpolation="nearest")
        symmetric = "左右対称な規則" if mirror_rule(rule) == rule else "左右対称でない規則"
        ax.set_title(f"規則 {rule}（{symmetric}）", fontsize=11)
        ax.axis("off")
    return fig


# ---------------------------------------------------------------- 対称性の破れ

def create_pitchfork_figure() -> Figure:
    """左右対称なポテンシャル V(x) = x⁴/4 − μx²/2 の形が、μ の符号で変わる様子の図を作る."""
    fig, axes = plt.subplots(1, 3, figsize=(10.0, 2.8), sharey=True)
    x = np.linspace(-1.8, 1.8, 400)
    for ax, mu in zip(axes, (-1.0, 0.0, 1.0)):
        v = x ** 4 / 4.0 - mu * x ** 2 / 2.0
        ax.plot(x, v, color=plot_utils.PALETTE[0], linewidth=2.0)
        minima = [0.0] if mu <= 0.0 else [-math.sqrt(mu), math.sqrt(mu)]
        for k, x0 in enumerate(minima):
            v0 = x0 ** 4 / 4.0 - mu * x0 ** 2 / 2.0
            filled = mu <= 0.0 or k == 1
            ax.add_patch(Circle((x0, v0 + 0.12), 0.12, facecolor=plot_utils.PALETTE[5] if filled else "none",
                                edgecolor=plot_utils.PALETTE[5], linestyle="-" if filled else "--"))
        ax.axvline(0.0, color="0.6", linewidth=0.8, linestyle=":")
        ax.set_title(f"$\\mu = {mu:g}$")
        ax.set_xlim(-1.8, 1.8)
        ax.set_ylim(-0.5, 1.6)
        ax.set_aspect("equal")
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlabel("$x$")
    axes[0].set_ylabel("$V(x)$")
    return fig


# ---------------------------------------------------------------- 分子の対称性

def create_molecules_figure() -> Figure:
    """アンモニア（真上から見た図）とベンゼンの原子の配置と、鏡映面の位置を示す図を作る."""
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 3.8))
    # アンモニア：中心の N（紙面の手前）と、下にある 3 つの H
    ax = axes[0]
    for k in range(3):
        angle = math.pi / 2.0 + k * 2.0 * math.pi / 3.0
        d = np.array([math.cos(angle), math.sin(angle)])
        plot_utils.draw_mirror(ax, -1.3 * d, 1.3 * d)
        h = 0.9 * d
        ax.plot([0.0, h[0]], [0.0, h[1]], color="0.3", linewidth=3.0, zorder=2)
        ax.add_patch(Circle((h[0], h[1]), 0.18, facecolor="white", edgecolor="0.2", zorder=3))
        ax.text(h[0], h[1], "H", ha="center", va="center", zorder=4)
    ax.add_patch(Circle((0.0, 0.0), 0.26, facecolor=plot_utils.PALETTE[0], edgecolor="0.2", zorder=3))
    ax.text(0.0, 0.0, "N", ha="center", va="center", color="white", zorder=4)
    plot_utils.setup_plane(ax, (-1.4, 1.4), (-1.4, 1.4), "アンモニア NH$_3$（$C_{3v}$）")
    # ベンゼン：正六角形に並ぶ 6 つの C と、外側の 6 つの H
    ax = axes[1]
    group = sym.generate_group([sym.rotation(math.pi / 3.0), sym.reflection(0.0)])
    for g in group:
        if sym.classify(g) == "鏡映":
            theta = 0.5 * math.atan2(g[1, 0], g[0, 0])
            d = np.array([math.cos(theta), math.sin(theta)])
            plot_utils.draw_mirror(ax, -1.45 * d, 1.45 * d, linewidth=1.0)
    for k in range(6):
        angle = k * math.pi / 3.0
        c = 0.7 * np.array([math.cos(angle), math.sin(angle)])
        c2 = 0.7 * np.array([math.cos(angle + math.pi / 3.0), math.sin(angle + math.pi / 3.0)])
        h = 1.2 * np.array([math.cos(angle), math.sin(angle)])
        ax.plot([c[0], c2[0]], [c[1], c2[1]], color="0.3", linewidth=3.0, zorder=2)
        ax.plot([c[0], h[0]], [c[1], h[1]], color="0.3", linewidth=2.0, zorder=2)
        ax.add_patch(Circle((c[0], c[1]), 0.17, facecolor="0.25", edgecolor="0.2", zorder=3))
        ax.text(c[0], c[1], "C", ha="center", va="center", color="white", fontsize=9, zorder=4)
        ax.add_patch(Circle((h[0], h[1]), 0.13, facecolor="white", edgecolor="0.2", zorder=3))
        ax.text(h[0], h[1], "H", ha="center", va="center", fontsize=8, zorder=4)
    plot_utils.setup_plane(ax, (-1.5, 1.5), (-1.5, 1.5), "ベンゼン C$_6$H$_6$（$D_{6h}$）")
    return fig


def make_figures(images: Path, videos: Path) -> None:
    """本文で使う図を書き出す."""
    plot_utils.save_figure(create_molecules_figure(), images / "ch17_molecules.svg")
    plot_utils.save_figure(create_automaton_figure(), images / "ch17_automaton.svg")
    plot_utils.save_figure(create_pitchfork_figure(), images / "ch17_pitchfork.svg")


def main() -> None:
    """ルービックキューブの手順の位数と、セルオートマトンの規則の鏡像を表示し、図を表示する."""
    print(f"ステッカーの数: {len(STICKERS)}")
    for moves in ("R", "R U", "R U R' U'", "R U2 D' B D'", "R2 U2"):
        print(f"手順 {moves:14s} の位数: {perm_order(sequence(moves))}")
    for rule in (30, 90, 110):
        print(f"規則 {rule} の鏡像は規則 {mirror_rule(rule)}、0/1 を反転した規則は {complement_rule(rule)}")
    direct, burnside = count_rule_classes()
    print(f"規則の種類（鏡像と反転を同一視）: 直接数えると {direct}、バーンサイドの補題で {burnside}")
    plot_utils.setup_font()
    create_molecules_figure()
    create_automaton_figure()
    create_pitchfork_figure()
    plt.show()


if __name__ == "__main__":
    main()
