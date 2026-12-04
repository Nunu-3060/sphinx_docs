"""本書の構成図（各章の主な前提の関係）を Graphviz で描く.

部と章の一覧から dot 言語のグラフを組み立て、Graphviz の dot コマンドで SVG にする。
実行には Graphviz（dot コマンド）が必要である。

使い方::

    python ch00_structure.py    # ch00_structure.svg をこのフォルダーに作る
"""

import shutil
import subprocess
from pathlib import Path

# 部の名前、枠の色、その部に含まれる章（番号と題名）
PARTS: list[tuple[str, str, list[tuple[int, str]]]] = [
    ("第 I 部 対称性とは何か", "#0072B2", [(1, "身の回りの対称性"), (2, "平面の等長変換")]),
    ("第 II 部 群論の基礎", "#0072B2",
     [(3, "群の定義と例"), (4, "部分群と生成元"), (5, "準同型と商群"), (6, "群作用と数え上げ")]),
    ("第 III 部 対称性の分類", "#009E73",
     [(7, "点群"), (8, "フリーズ群"), (9, "格子と結晶学的制限"), (10, "壁紙群")]),
    ("第 IV 部 タイリング", "#E69F00",
     [(11, "タイリングの基礎"), (12, "タイルの形"), (13, "非周期タイリング"), (14, "球面・双曲平面のタイリング")]),
    ("第 V 部 可視化", "#CC79A7", [(15, "Python による対称パターン生成"), (16, "GLSL によるタイリング")]),
    ("第 VI 部 発展", "#999999", [(17, "対称性の応用と広がり")]),
]

# 主な前提の関係（a 章を読んでから b 章を読む）
EDGES: list[tuple[int, int]] = [
    (1, 2), (2, 3), (3, 4), (4, 5), (4, 6), (3, 7), (4, 8), (7, 8), (8, 9), (9, 10), (6, 10),
    (10, 11), (11, 12), (11, 13), (11, 14), (10, 15), (10, 16), (14, 16), (10, 17),
]


def structure_dot() -> str:
    """本書の構成を表す dot 言語のテキストを返す（クラスターが部、ノードが章）."""
    lines = [
        "digraph structure {",
        '    graph [rankdir=TB, nodesep=0.25, ranksep=0.35, fontname="sans-serif", fontsize=11];',
        '    node [shape=box, style="rounded,filled", fillcolor="#F4F4F4", color="#888888",'
        ' fontname="sans-serif", fontsize=10];',
        '    edge [color="#666666", arrowsize=0.7];',
    ]
    for i, (name, color, chapters) in enumerate(PARTS, start=1):
        lines.append(f'    subgraph cluster_{i} {{ label="{name}"; style="rounded"; color="{color}";')
        for number, title in chapters:
            lines.append(f'        c{number} [label="{number} {title}"];')
        lines.append("    }")
    for a, b in EDGES:
        lines.append(f"    c{a} -> c{b};")
    lines.append("}")
    return "\n".join(lines) + "\n"


def render_dot(source: str, path: Path) -> None:
    """dot 言語のテキスト source を dot コマンドで SVG にして path に保存する."""
    command = shutil.which("dot")
    if command is None:
        raise RuntimeError("Graphviz の dot コマンドが見つからない")
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([command, "-Tsvg", "-o", str(path)], input=source.encode("utf-8"), check=True)


def make_figures(images: Path, videos: Path) -> None:
    """本書の構成図を images に保存する."""
    render_dot(structure_dot(), images / "ch00_structure.svg")


def main() -> None:
    """本書の構成図を、このフォルダーに ch00_structure.svg として保存する."""
    path = Path(__file__).resolve().parent / "ch00_structure.svg"
    render_dot(structure_dot(), path)
    print(f"{path} を作った")


if __name__ == "__main__":
    main()
