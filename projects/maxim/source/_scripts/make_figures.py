"""本文で使用する matplotlib の図（主な出典の年表）を生成する。"""

import os

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

JP_FONTS = ["Yu Gothic", "Meiryo", "MS Gothic", "Noto Sans CJK JP", "IPAexGothic"]

# (年, 名称, 地域の色分けキー, 縦位置, 文字の揃え)。紀元前は負の数。成立年はおおよその値。
EVENTS = [
    (-1750, "ハンムラビ法典", "west", 1.6, "center"),
    (-550, "イソップ（寓話の語り手）", "west", 2.9, "center"),
    (-400, "ヒポクラテス派の『箴言』", "west", 1.0, "right"),
    (-23, "ホラティウス『歌章』", "west", 2.0, "center"),
    (100, "新約聖書の諸文書", "west", 1.0, "left"),
    (1258, "サアディー『薔薇園』", "west", 2.0, "right"),
    (1670, "パスカル『パンセ』", "west", 1.0, "right"),
    (1733, "フランクリン『貧しいリチャードの暦』", "west", 2.9, "right"),
    (-500, "孔子（『論語』は没後に編纂）", "east", -1.0, "right"),
    (-300, "『老子』『荘子』", "east", -2.1, "center"),
    (-91, "司馬遷『史記』", "east", -3.0, "center"),
    (1330, "吉田兼好『徒然草』", "east", -2.2, "right"),
    (1424, "世阿弥『花鏡』", "east", -1.0, "left"),
    (1800, "江戸いろはかるた", "east", -2.8, "center"),
]

COLORS = {"west": "#3b6ea8", "east": "#b5462f"}


def _set_japanese_font() -> None:
    available = {f.name for f in font_manager.fontManager.ttflist}
    for name in JP_FONTS:
        if name in available:
            plt.rcParams["font.family"] = name
            return


def _year_label(year: int) -> str:
    return f"前 {-year} 年" if year < 0 else f"{year} 年"


def make_timeline(path: str) -> None:
    """主な出典の成立時期を年表にする。"""
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.axhline(0, color="#444444", linewidth=1.2)
    for year, name, key, y, ha in EVENTS:
        color = COLORS[key]
        ax.plot([year, year], [0, y], color=color, linewidth=0.8)
        ax.plot(year, 0, "o", color=color, markersize=5)
        va = "bottom" if y > 0 else "top"
        ax.text(year, y, f"{name}\n{_year_label(year)}頃", ha=ha, va=va, fontsize=10, color=color)
    ticks = [-2000, -1500, -1000, -500, 1, 500, 1000, 1500, 2000]
    ax.set_xticks(ticks)
    ax.set_xticklabels([_year_label(t) if t != 1 else "紀元 1 年" for t in ticks], fontsize=9.5)
    ax.set_xlim(-2000, 2050)
    ax.set_ylim(-3.9, 3.9)
    ax.set_yticks([])
    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.text(-1980, 3.8, "■ 西方（地中海・中東・欧米）", color=COLORS["west"], fontsize=10.5, va="top")
    ax.text(-1980, -3.8, "■ 東方（中国・日本）", color=COLORS["east"], fontsize=10.5, va="bottom")
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def main(out_dir: str) -> None:
    os.makedirs(out_dir, exist_ok=True)
    _set_japanese_font()
    plt.rcParams["svg.fonttype"] = "none"
    make_timeline(os.path.join(out_dir, "timeline.svg"))


if __name__ == "__main__":
    main(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_images"))
