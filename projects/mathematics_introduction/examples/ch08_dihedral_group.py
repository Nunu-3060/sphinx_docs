"""正三角形の対称性のなす群 (二面体群 D3) の群表を作る.

目的:
    正三角形を自分自身に重ねる 6 つの変換 (回転 3 つと裏返し 3 つ) が群をなすことを確かめる。

方法:
    頂点に 0, 1, 2 の番号を付け、各変換を「頂点 i を頂点 p[i] に移す」というタプル p (置換) で表す。
    合成 a∘b (先に b、次に a) を計算して群表 (ケーリー表) を作り、
    結合法則・単位元・逆元の存在と、演算が可換でないことをすべての組合せについて確認する。
    群表は matplotlib で色分けして表示する。
    print の出力では、文字コードの都合で r² を r2、a∘b を a*b と書く。

実行方法:
    python ch08_dihedral_group.py          # 結果を表示し、群表をウィンドウに表示する
    python ch08_dihedral_group.py --save   # 群表を ch08_dihedral_group.png に保存する

関連する章:
    第 8 章 代数学 (群の定義と例)
"""

from itertools import product

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from plot_utils import parse_save_flag, show_or_save

Perm = tuple[int, ...]

# 頂点 i の移り先を並べたタプル。r は 120° 回転、s0 は頂点 0 を通る軸での裏返し。
ELEMENTS: dict[str, Perm] = {
    'e': (0, 1, 2),
    'r': (1, 2, 0),
    'r2': (2, 0, 1),
    's0': (0, 2, 1),
    's1': (2, 1, 0),
    's2': (1, 0, 2),
}
NAMES: dict[Perm, str] = {perm: name for name, perm in ELEMENTS.items()}
LABELS = {'r2': 'r²'}  # 図での表示名


def compose(a: Perm, b: Perm) -> Perm:
    """合成 a∘b (先に b を施し、次に a を施す) を返す."""
    return tuple(a[b[i]] for i in range(len(b)))


def cayley_table(names: list[str]) -> list[list[str]]:
    """行 a・列 b の位置に a∘b の名前を書いた群表を返す."""
    return [[NAMES[compose(ELEMENTS[a], ELEMENTS[b])] for b in names] for a in names]


def check_group_axioms(names: list[str]) -> None:
    """閉じていること・結合法則・単位元・逆元の存在を確認し、結果を表示する."""
    perms = [ELEMENTS[name] for name in names]
    closed = all(compose(a, b) in NAMES for a, b in product(perms, repeat=2))
    associative = all(compose(compose(a, b), c) == compose(a, compose(b, c)) for a, b, c in product(perms, repeat=3))
    identity = ELEMENTS['e']
    is_identity = all(compose(identity, a) == a == compose(a, identity) for a in perms)
    inverses = {NAMES[a]: NAMES[b] for a in perms for b in perms if compose(a, b) == identity}
    print(f'閉じている: {closed}')
    print(f'結合法則 (6^3 = 216 通りすべて): {associative}')
    print(f'e は単位元: {is_identity}')
    print('逆元:', ', '.join(f'inv({a}) = {b}' for a, b in inverses.items()))


def check_commutativity(names: list[str]) -> None:
    """a∘b ≠ b∘a となる組の例を表示する."""
    pairs = [(a, b) for a, b in product(names, repeat=2)
             if compose(ELEMENTS[a], ELEMENTS[b]) != compose(ELEMENTS[b], ELEMENTS[a])]
    print(f'a*b != b*a となる (a, b) の組: {len(pairs)} 組 / 36 組')
    a, b = 'r', 's0'
    ab = NAMES[compose(ELEMENTS[a], ELEMENTS[b])]
    ba = NAMES[compose(ELEMENTS[b], ELEMENTS[a])]
    print(f'例: {a}*{b} = {ab}, {b}*{a} = {ba}')


def plot_table(names: list[str], table: list[list[str]]) -> Figure:
    """群表を、要素ごとに色を変えて描く."""
    index = {name: k for k, name in enumerate(names)}
    values = np.array([[index[entry] for entry in row] for row in table])
    fig, ax = plt.subplots(figsize=(5.5, 5.0))
    ax.imshow(values, cmap='tab10', vmin=0, vmax=9, alpha=0.55)
    for i, row in enumerate(table):
        for j, entry in enumerate(row):
            ax.text(j, i, LABELS.get(entry, entry), ha='center', va='center', fontsize=15)
    ticks = list(range(len(names)))
    labels = [LABELS.get(name, name) for name in names]
    ax.set_xticks(ticks, labels, fontsize=13)
    ax.set_yticks(ticks, labels, fontsize=13)
    ax.xaxis.tick_top()
    ax.set_xlabel('b (先に施す変換)', fontsize=11)
    ax.xaxis.set_label_position('top')
    ax.set_ylabel('a (後に施す変換)', fontsize=11)
    ax.set_title('正三角形の対称性の群表 (a∘b)', fontsize=13, y=-0.1)
    fig.tight_layout()
    return fig


def main() -> None:
    """群表を作り、群の公理と非可換性を確認する."""
    save = parse_save_flag('正三角形の対称性の群 (D3) の群表を作る')
    names = list(ELEMENTS)
    table = cayley_table(names)
    print('群表 (行 a, 列 b に a*b):')
    print('     ' + ' '.join(f'{b:>3}' for b in names))
    for a, row in zip(names, table):
        print(f'{a:>3} |' + ' '.join(f'{entry:>3}' for entry in row))
    check_group_axioms(names)
    check_commutativity(names)
    fig = plot_table(names, table)
    show_or_save(fig, __file__, save)


if __name__ == '__main__':
    main()
