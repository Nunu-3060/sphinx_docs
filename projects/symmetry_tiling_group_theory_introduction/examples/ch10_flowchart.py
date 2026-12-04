"""第 10 章 壁紙群を判定するフローチャートを Graphviz で描く.

平面の周期模様を見て、最小の回転（回転の位数の最大値）と、鏡映・映進の有無を
順に調べると、17 種類の壁紙群のどれに当たるかが分かる。
"""

from pathlib import Path

from frieze import render_graphviz

FLOWCHART = r"""
digraph wallpaper {
    graph [rankdir=LR, ordering=out, nodesep=0.12, ranksep=0.3, fontname="Yu Gothic", bgcolor="transparent"];
    node [fontname="Yu Gothic", fontsize=10, shape=box, style="rounded,filled", fillcolor="#F2F2F2"];
    edge [fontname="Yu Gothic", fontsize=9];

    start [label="回転の位数の\n最大値は"];

    m1 [label="鏡映の軸が\nあるか"];
    g1 [label="鏡映の軸上にない\n映進の軸があるか"];
    h1 [label="映進の軸が\nあるか"];

    m2 [label="鏡映の軸が\nあるか"];
    d2 [label="鏡映の軸が\n2 方向にあるか"];
    c2 [label="鏡映の軸上にない\n2 回回転の中心があるか"];
    h2 [label="映進の軸が\nあるか"];

    m3 [label="鏡映の軸が\nあるか"];
    c3 [label="すべての 3 回回転の\n中心が鏡映の軸上にあるか"];

    m4 [label="鏡映の軸が\nあるか"];
    c4 [label="4 回回転の中心が\n鏡映の軸上にあるか"];

    m6 [label="鏡映の軸が\nあるか"];

    node [shape=box, style="filled", fillcolor="#CFE3F2", fontsize=11];
    cm [label="cm  *x"]; pm [label="pm  **"]; pg [label="pg  xx"]; p1 [label="p1  o"];
    cmm [label="cmm  2*22"]; pmm [label="pmm  *2222"]; pmg [label="pmg  22*"];
    pgg [label="pgg  22x"]; p2 [label="p2  2222"];
    p3m1 [label="p3m1  *333"]; p31m [label="p31m  3*3"]; p3 [label="p3  333"];
    p4m [label="p4m  *442"]; p4g [label="p4g  4*2"]; p4 [label="p4  442"];
    p6m [label="p6m  *632"]; p6 [label="p6  632"];

    start -> m1 [label="1（回転なし）"];
    start -> m2 [label="2"];
    start -> m3 [label="3"];
    start -> m4 [label="4"];
    start -> m6 [label="6"];

    m1 -> g1 [label="はい"];
    m1 -> h1 [label="いいえ"];
    g1 -> cm [label="はい"];
    g1 -> pm [label="いいえ"];
    h1 -> pg [label="はい"];
    h1 -> p1 [label="いいえ"];

    m2 -> d2 [label="はい"];
    m2 -> h2 [label="いいえ"];
    d2 -> c2 [label="はい"];
    d2 -> pmg [label="いいえ"];
    c2 -> cmm [label="はい"];
    c2 -> pmm [label="いいえ"];
    h2 -> pgg [label="はい"];
    h2 -> p2 [label="いいえ"];

    m3 -> c3 [label="はい"];
    m3 -> p3 [label="いいえ"];
    c3 -> p3m1 [label="はい"];
    c3 -> p31m [label="いいえ"];

    m4 -> c4 [label="はい"];
    m4 -> p4 [label="いいえ"];
    c4 -> p4m [label="はい"];
    c4 -> p4g [label="いいえ"];

    m6 -> p6m [label="はい"];
    m6 -> p6 [label="いいえ"];
}
"""


def make_figures(images: Path, videos: Path) -> None:
    """フローチャートの SVG を書き出す."""
    render_graphviz(FLOWCHART, images / "ch10_flowchart.svg")


def main() -> None:
    """フローチャートの dot 言語のソースを表示する（dot コマンドで画像にできる）."""
    print(FLOWCHART)


if __name__ == "__main__":
    main()
