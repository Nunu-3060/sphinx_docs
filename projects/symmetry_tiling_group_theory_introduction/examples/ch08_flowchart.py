"""第 8 章 フリーズ群を判定するフローチャートを Graphviz で描く.

帯状の模様を見て、質問に「はい」「いいえ」で答えていくと、7 種類のフリーズ群の
どれに当たるかが分かる。
"""

from pathlib import Path

from frieze import render_graphviz

FLOWCHART = r"""
digraph frieze {
    graph [rankdir=TB, ordering=out, nodesep=0.3, ranksep=0.35, fontname="Yu Gothic", bgcolor="transparent"];
    node [fontname="Yu Gothic", fontsize=11, shape=box, style="rounded,filled", fillcolor="#F2F2F2"];
    edge [fontname="Yu Gothic", fontsize=10];

    q1 [label="帯の中心線が\n鏡映の軸か"];
    q2 [label="帯に垂直な\n鏡映の軸があるか"];
    q3 [label="帯に垂直な\n鏡映の軸があるか"];
    q4 [label="2 回回転の\n中心があるか"];
    q5 [label="2 回回転の\n中心があるか"];
    q6 [label="映進の軸があるか"];

    node [shape=box, style="filled", fillcolor="#CFE3F2", fontsize=12];
    p2mm [label="p2mm\n*22∞"];
    p11m [label="p11m\n∞*"];
    p2mg [label="p2mg\n2*∞"];
    p1m1 [label="p1m1\n*∞∞"];
    p2 [label="p2\n22∞"];
    p11g [label="p11g\n∞x"];
    p1 [label="p1\n∞∞"];

    q1 -> q2 [label="はい"];
    q1 -> q3 [label="いいえ"];
    q2 -> p2mm [label="はい"];
    q2 -> p11m [label="いいえ"];
    q3 -> q4 [label="はい"];
    q3 -> q5 [label="いいえ"];
    q4 -> p2mg [label="はい"];
    q4 -> p1m1 [label="いいえ"];
    q5 -> p2 [label="はい"];
    q5 -> q6 [label="いいえ"];
    q6 -> p11g [label="はい"];
    q6 -> p1 [label="いいえ"];
}
"""


def make_figures(images: Path, videos: Path) -> None:
    """フローチャートの SVG を書き出す."""
    render_graphviz(FLOWCHART, images / "ch08_flowchart.svg")


def main() -> None:
    """フローチャートの dot 言語のソースを表示する（dot コマンドで画像にできる）."""
    print(FLOWCHART)


if __name__ == "__main__":
    main()
