"""本文で使う図を生成する.

Sphinx のビルド開始時に conf.py から main() が呼び出される。
単独で実行しても同じ図を生成できる。
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.lines import Line2D

OUT_DIR = Path(__file__).resolve().parent.parent / "images"

plt.switch_backend("Agg")  # 画面に表示せず、ファイルにだけ描画する
plt.rcParams["font.family"] = ["Meiryo", "Yu Gothic", "sans-serif"]

TRACKED_COLOR = "#d62728"
ESTIMATED_COLOR = "#9e9e9e"
BODY_COLOR = "#5b6b7a"

# 人型の模式図の関節の座標（x, y）
JOINTS: dict[str, tuple[float, float]] = {
    "頭": (0.0, 9.0),
    "胸": (0.0, 7.2),
    "腰": (0.0, 5.0),
    "左肘": (-1.6, 6.0),
    "右肘": (1.6, 6.0),
    "左手": (-2.4, 4.6),
    "右手": (2.4, 4.6),
    "左膝": (-0.8, 2.6),
    "右膝": (0.8, 2.6),
    "左足": (-1.0, 0.2),
    "右足": (1.0, 0.2),
}

# 関節どうしを結ぶ骨
BONES: list[tuple[str, str]] = [
    ("頭", "胸"), ("胸", "腰"),
    ("胸", "左肘"), ("左肘", "左手"),
    ("胸", "右肘"), ("右肘", "右手"),
    ("腰", "左膝"), ("左膝", "左足"),
    ("腰", "右膝"), ("右膝", "右足"),
]

# トラッキング方式ごとに、センサーで位置を測る部位
TRACKING_PATTERNS: list[tuple[str, list[str]]] = [
    ("3 点トラッキング\n（VR 機器のみ）", ["頭", "左手", "右手"]),
    ("6 点トラッキング\n（腰と両足を追加）", ["頭", "左手", "右手", "腰", "左足", "右足"]),
    ("11 点トラッキング\n（胸・肘・膝も追加）", list(JOINTS.keys())),
]


def draw_body(ax: Axes, title: str, tracked: list[str]) -> None:
    """人型の模式図を描き、トラッキングされる部位を強調する."""
    for start, end in BONES:
        (x0, y0), (x1, y1) = JOINTS[start], JOINTS[end]
        ax.plot([x0, x1], [y0, y1], color=BODY_COLOR, linewidth=3, solid_capstyle="round", zorder=1)
    for name, (x, y) in JOINTS.items():
        is_tracked = name in tracked
        size = 260 if name == "頭" else 140
        ax.scatter(
            x, y, s=size, zorder=2,
            color=TRACKED_COLOR if is_tracked else "white",
            edgecolors=TRACKED_COLOR if is_tracked else ESTIMATED_COLOR,
            linewidths=2,
        )
    ax.set_title(title, fontsize=11)
    ax.set_xlim(-3.4, 3.4)
    ax.set_ylim(-0.6, 10.0)
    ax.set_aspect("equal")
    ax.axis("off")


def fig_tracking_points() -> None:
    """トラッキング方式による、位置を測る部位の違い."""
    fig, axes = plt.subplots(1, 3, figsize=(9, 4.6))
    for ax, (title, tracked) in zip(axes, TRACKING_PATTERNS):
        draw_body(ax, title, tracked)
    legend_items = [
        Line2D([0], [0], marker="o", linestyle="", markersize=9,
               markerfacecolor=TRACKED_COLOR, markeredgecolor=TRACKED_COLOR, label="センサーで位置を測る部位"),
        Line2D([0], [0], marker="o", linestyle="", markersize=9,
               markerfacecolor="white", markeredgecolor=ESTIMATED_COLOR, label="ソフトウェアが推定する部位"),
    ]
    fig.legend(handles=legend_items, loc="lower center", ncol=2, frameon=False, fontsize=10)
    fig.tight_layout(rect=(0.0, 0.08, 1.0, 1.0))
    fig.savefig(OUT_DIR / "tracking_points.png", dpi=100)
    plt.close(fig)


def main() -> None:
    """すべての図を生成する."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig_tracking_points()
    print(f"generated figures in {OUT_DIR}")


if __name__ == "__main__":
    main()
