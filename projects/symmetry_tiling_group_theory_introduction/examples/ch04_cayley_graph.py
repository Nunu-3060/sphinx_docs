"""二面体群 D_n のケーリーグラフを Graphviz の dot 言語で書き出す（第 4 章）.

群の元を頂点とし、各元 g から g r（回転の生成元 r を右から掛けた元）へ青い矢印を、
g と g s（鏡映の生成元 s を右から掛けた元）を赤い線で結ぶ。s は 2 回掛けると元に
戻るので、向きのない線で描く。

実行すると dot 言語のテキストを表示する。Graphviz がインストールされていれば、
python ch04_cayley_graph.py > d4.dot としてから dot -Tsvg d4.dot -o d4.svg で図にできる。
"""

import math
import shutil
import subprocess
from pathlib import Path

from rosette import dihedral_group, name_of
from symmetry import reflection, rotation


# 数字を Unicode の上付き数字に置き換える表
SUPERSCRIPTS = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")


def html_name(name: str) -> str:
    """'r^2 s' のような名前を、Graphviz の HTML 風ラベル（指数は Unicode の上付き数字）に直す."""
    if name == "e":
        return "<I>e</I>"
    result = ""
    for token in name.split():
        if token.startswith("r^"):
            result += "<I>r</I>" + token[2:].translate(SUPERSCRIPTS)
        else:
            result += "".join(f"<I>{c}</I>" for c in token)
    return result


def cayley_graph_dot(n: int) -> str:
    """D_n のケーリーグラフを表す dot 言語のテキストを返す.

    回転 r^k を外側の円に、鏡映 r^k s を内側の円に並べる（neato で座標を固定して描く）。
    """
    group = dihedral_group(n)
    r = rotation(2.0 * math.pi / n)
    s = reflection(0.0)
    lines = [
        "graph G {",
        '  graph [bgcolor="transparent"];',
        '  node [shape=circle, width=0.55, fixedsize=true, fontname="serif", fontsize=16,'
        ' style=filled, fillcolor="#f4f4f4"];',
        "  edge [penwidth=1.6];",
    ]
    for i, (name, _) in enumerate(group):
        k = i % n
        radius = 2.2 if i < n else 1.1
        # 鏡映 r^k s は、外側の r^k の内側に置く（r^k と r^k s は s の線で結ばれる）
        # n が偶数なら正 n 角形の辺が水平になるように回しておく
        start = math.pi / 2.0 + (math.pi / n if n % 2 == 0 else 0.0)
        angle = start - 2.0 * math.pi * k / n
        x, y = radius * math.cos(angle), radius * math.sin(angle)
        lines.append(f'  v{i} [label=<{html_name(name)}>, pos="{x:.3f},{y:.3f}!"];')
    names = [name for name, _ in group]
    for i, (_, g) in enumerate(group):
        # g から g r（= g ∘ r）への有向辺（無向グラフの中では dir=forward で矢印を付ける）
        j = names.index(name_of(g @ r, group))
        lines.append(f'  v{i} -- v{j} [dir=forward, color="#0072B2", arrowsize=0.8];')
    for i, (_, g) in enumerate(group):
        j = names.index(name_of(g @ s, group))
        if i < j:
            lines.append(f'  v{i} -- v{j} [color="#D55E00"];')
    lines.append("}")
    return "\n".join(lines) + "\n"


def render_dot(source: str, path: Path, engine: str = "dot") -> None:
    """dot 言語のテキスト source を、Graphviz のコマンド engine で SVG にして path に保存する."""
    command = shutil.which(engine)
    if command is None:
        raise RuntimeError(f"Graphviz のコマンド {engine} が見つからない")
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([command, "-Tsvg", "-o", str(path)], input=source.encode("utf-8"), check=True)


def make_figures(images: Path, videos: Path) -> None:
    """D_4 と D_3 のケーリーグラフの SVG を作る."""
    render_dot(cayley_graph_dot(4), images / "ch04_cayley_d4.svg", engine="neato")
    render_dot(cayley_graph_dot(3), images / "ch04_cayley_d3.svg", engine="neato")


def main() -> None:
    """D_4 のケーリーグラフを dot 言語で表示する."""
    print(cayley_graph_dot(4), end="")


if __name__ == "__main__":
    main()
