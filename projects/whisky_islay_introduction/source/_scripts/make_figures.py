"""本文で使う図（PNG）を生成する。

conf.py からビルド開始時に呼び出される。単体で実行すると source/_generated に図を出力する。
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Polygon  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

# 色（白い背景の上で読みやすい値）
SERIES_COLOR = "#2a78d6"
ACCENT_COLOR = "#c2410c"
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID_COLOR = "#e4e3df"
SURFACE_COLOR = "#ffffff"
LAND_COLOR = "#ece6d3"
LAND_EDGE = "#a89f84"
SEA_COLOR = "#eef5fb"

# 日本語を表示できるフォント（Windows 標準のフォントを優先順に並べる）
FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/YuGothM.ttc"),
    Path("C:/Windows/Fonts/meiryo.ttc"),
    Path("C:/Windows/Fonts/msgothic.ttc"),
]
BOLD_FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/YuGothB.ttc"),
    Path("C:/Windows/Fonts/meiryob.ttc"),
]

DPI = 150

# アイラ島の海岸線（経度, 緯度）。形をつかむための簡略な多角形で、正確な地図ではない。
ISLAY_OUTLINE: list[tuple[float, float]] = [
    (-6.150, 55.935), (-6.130, 55.900), (-6.115, 55.860), (-6.100, 55.835),
    (-6.060, 55.800), (-6.030, 55.760), (-6.020, 55.710), (-6.050, 55.660),
    (-6.095, 55.636), (-6.130, 55.628), (-6.160, 55.623), (-6.190, 55.619),
    (-6.220, 55.612), (-6.270, 55.598), (-6.330, 55.585), (-6.345, 55.620),
    (-6.300, 55.655), (-6.290, 55.680), (-6.310, 55.720), (-6.300, 55.740),
    (-6.295, 55.755), (-6.260, 55.780), (-6.300, 55.790), (-6.330, 55.785),
    (-6.355, 55.772), (-6.375, 55.745), (-6.400, 55.715), (-6.450, 55.690),
    (-6.500, 55.675), (-6.520, 55.700), (-6.490, 55.740), (-6.470, 55.775),
    (-6.460, 55.800), (-6.430, 55.840), (-6.390, 55.875), (-6.350, 55.850),
    (-6.330, 55.820), (-6.310, 55.850), (-6.280, 55.900), (-6.220, 55.920),
]

# ジュラ島の南西部（同上）
JURA_OUTLINE: list[tuple[float, float]] = [
    (-6.088, 55.850), (-6.090, 55.880), (-6.070, 55.915), (-6.030, 55.950),
    (-5.980, 55.980), (-5.900, 56.000), (-5.900, 55.820), (-5.960, 55.815),
    (-6.020, 55.818), (-6.065, 55.832),
]


@dataclass(frozen=True)
class MapPoint:
    """地図に載せる地点。"""

    name: str
    lon: float
    lat: float
    label_lon: float
    label_lat: float
    is_distillery: bool


@dataclass(frozen=True)
class TimelineEvent:
    """年表の 1 つの出来事。"""

    year: int
    lane: int
    label: str
    offset: float


@dataclass(frozen=True)
class Brand:
    """香味マップに載せる製品。"""

    name: str
    body: float
    smoky: float
    dx: float
    dy: float


def _find_font(candidates: list[Path]) -> Path:
    """候補の中から最初に見つかったフォントファイルを返す。"""
    for path in candidates:
        if path.exists():
            return path
    raise FileNotFoundError("日本語フォントが見つからない: " + ", ".join(str(p) for p in candidates))


def _setup_matplotlib() -> None:
    """matplotlib で日本語を表示できるように設定する。"""
    font_path = _find_font(FONT_CANDIDATES)
    font_manager.fontManager.addfont(str(font_path))
    family = font_manager.FontProperties(fname=str(font_path)).get_name()
    plt.rcParams["font.family"] = family
    plt.rcParams["axes.edgecolor"] = GRID_COLOR
    plt.rcParams["axes.labelcolor"] = TEXT_SECONDARY
    plt.rcParams["xtick.color"] = TEXT_SECONDARY
    plt.rcParams["ytick.color"] = TEXT_SECONDARY
    plt.rcParams["text.color"] = TEXT_PRIMARY


def make_scotch_regions(path: Path) -> None:
    """スコッチの生産地域の位置関係を模式図に描く。"""
    # (地域名, 中心 x, 中心 y, 幅, 高さ, 補足)
    regions = [
        ("アイランズ", 2.2, 7.6, 2.6, 1.0, "スカイ島・オークニー諸島など"),
        ("ハイランド", 5.0, 6.2, 3.0, 1.6, "北部の広い地域"),
        ("スペイサイド", 8.0, 6.4, 2.4, 1.0, "スペイ川の流域"),
        ("ローランド", 6.4, 2.8, 3.2, 1.2, "南部"),
        ("キャンベルタウン", 3.4, 1.6, 2.6, 1.0, "キンタイア半島の町"),
        ("アイラ", 1.0, 3.6, 1.8, 1.0, "本書で扱う島"),
    ]
    fig, ax = plt.subplots(figsize=(9, 6.2), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    ax.set_facecolor(SURFACE_COLOR)

    for name, cx, cy, w, h, note in regions:
        is_islay = name == "アイラ"
        face = SERIES_COLOR if is_islay else "#f3f1ea"
        edge = SERIES_COLOR if is_islay else LAND_EDGE
        text_color = SURFACE_COLOR if is_islay else TEXT_PRIMARY
        box = FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle="round,pad=0.08,rounding_size=0.25",
                             facecolor=face, edgecolor=edge, linewidth=1.5, zorder=2)
        ax.add_patch(box)
        ax.text(cx, cy + 0.12, name, ha="center", va="center", fontsize=12, color=text_color, zorder=3)
        ax.text(cx, cy - 0.25, note, ha="center", va="center", fontsize=8, color=text_color, zorder=3)

    ax.annotate("北", xy=(9.4, 9.0), xytext=(9.4, 8.0), ha="center", fontsize=10, color=TEXT_SECONDARY,
                arrowprops={"arrowstyle": "-|>", "color": TEXT_SECONDARY})
    ax.text(5.0, 0.2, "位置関係を示す模式図であり、地域の形や大きさは実際とは異なる。", ha="center",
            fontsize=8, color=TEXT_SECONDARY)
    ax.set_xlim(-0.3, 10)
    ax.set_ylim(0, 9.2)
    ax.set_aspect("equal")
    ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_islay_map(path: Path) -> None:
    """アイラ島の簡略地図に蒸留所の位置を描く。"""
    points = [
        MapPoint("アードベッグ", -6.108, 55.641, -6.020, 55.575, True),
        MapPoint("ラガヴーリン", -6.126, 55.636, -6.105, 55.555, True),
        MapPoint("ラフロイグ", -6.152, 55.630, -6.185, 55.545, True),
        MapPoint("ポートエレン", -6.182, 55.632, -6.215, 55.660, True),
        MapPoint("ポートエレン（港）", -6.190, 55.626, -6.330, 55.565, False),
        MapPoint("ラガンベイ", -6.255, 55.692, -6.200, 55.715, True),
        MapPoint("ボウモア", -6.289, 55.757, -6.215, 55.752, True),
        MapPoint("ブルックラディ", -6.361, 55.767, -6.425, 55.800, True),
        MapPoint("キルホーマン", -6.446, 55.786, -6.560, 55.815, True),
        MapPoint("カリラ", -6.109, 55.854, -6.190, 55.845, True),
        MapPoint("アードナホー", -6.114, 55.869, -6.205, 55.872, True),
        MapPoint("ブナハーブン", -6.126, 55.884, -6.215, 55.902, True),
        MapPoint("ポートアスケイグ（港）", -6.107, 55.847, -5.960, 55.790, False),
        MapPoint("空港", -6.257, 55.682, -6.330, 55.650, False),
    ]
    aspect = 1.0 / math.cos(math.radians(55.75))

    fig, ax = plt.subplots(figsize=(9, 8.6), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    ax.set_facecolor(SEA_COLOR)

    ax.add_patch(Polygon(ISLAY_OUTLINE, closed=True, facecolor=LAND_COLOR, edgecolor=LAND_EDGE, linewidth=1.2,
                         zorder=1))
    ax.add_patch(Polygon(JURA_OUTLINE, closed=True, facecolor="#f4f1e6", edgecolor=LAND_EDGE, linewidth=1.0,
                         linestyle="--", zorder=1))

    for point in points:
        marker = "o" if point.is_distillery else "s"
        color = SERIES_COLOR if point.is_distillery else TEXT_SECONDARY
        size = 8 if point.is_distillery else 6
        ax.plot(point.lon, point.lat, marker, markersize=size, color=color, markeredgecolor=SURFACE_COLOR,
                markeredgewidth=1.5, zorder=4)
        ax.plot([point.lon, point.label_lon], [point.lat, point.label_lat], color=TEXT_SECONDARY, linewidth=0.6,
                zorder=3)
        ax.text(point.label_lon, point.label_lat, point.name, ha="center", va="center",
                fontsize=10 if point.is_distillery else 9, color=TEXT_PRIMARY, zorder=5,
                bbox={"boxstyle": "round,pad=0.2", "facecolor": SURFACE_COLOR, "edgecolor": "none", "alpha": 0.85})

    # 地名（地域・海・島）
    area_labels = [
        ("リンズ半島", -6.455, 55.735),
        ("インダール湾", -6.302, 55.777),
        ("オア半島", -6.290, 55.615),
        ("キルダルトン地区", -6.090, 55.700),
        ("アイラ海峡", -6.075, 55.900),
        ("ジュラ島", -5.950, 55.900),
        ("大西洋", -6.580, 55.640),
    ]
    for name, lon, lat in area_labels:
        ax.text(lon, lat, name, ha="center", va="center", fontsize=9, color=TEXT_SECONDARY, style="italic",
                zorder=2)

    ax.set_xlim(-6.64, -5.88)
    ax.set_ylim(55.53, 55.97)
    ax.set_aspect(aspect)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color(GRID_COLOR)
    ax.text(-6.63, 55.535, "海岸線は簡略化しており、正確な地図ではない。● 蒸留所　■ その他の地点", ha="left",
            va="bottom", fontsize=8, color=TEXT_SECONDARY)
    ax.annotate("北", xy=(-5.91, 55.96), xytext=(-5.91, 55.925), ha="center", fontsize=10, color=TEXT_SECONDARY,
                arrowprops={"arrowstyle": "-|>", "color": TEXT_SECONDARY})

    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_timeline(path: Path) -> None:
    """アイラの蒸留所の歴史を年表に描く。"""
    lanes = ["創業・新設", "閉鎖・休止", "再開・その他"]
    events = [
        TimelineEvent(1779, 0, "1779 年\nボウモア", 0.28),
        TimelineEvent(1815, 0, "1815 年\nアードベッグ\nラフロイグ", -0.30),
        TimelineEvent(1816, 0, "1816 年\nラガヴーリン", 0.28),
        TimelineEvent(1846, 0, "1846 年\nカリラ", -0.30),
        TimelineEvent(1825, 0, "1825 年\nポートエレン", 0.75),
        TimelineEvent(1881, 0, "1881 年\nブナハーブン\nブルックラディ", 0.28),
        TimelineEvent(2005, 0, "2005 年\nキルホーマン", 0.28),
        TimelineEvent(2019, 0, "2019 年\nアードナホー", -0.30),
        TimelineEvent(2026, 0, "2026 年\nラガンベイ", 0.75),
        TimelineEvent(1929, 1, "1929 年\nロッホインダール", 0.28),
        TimelineEvent(1962, 1, "1962 年\nモルトミル", -0.30),
        TimelineEvent(1981, 1, "1981 年\nアードベッグ休止", 0.28),
        TimelineEvent(1983, 1, "1983 年\nポートエレン", -0.30),
        TimelineEvent(1994, 1, "1994 年\nブルックラディ休止", 0.75),
        TimelineEvent(1823, 2, "1823 年\n物品税法の成立", 0.28),
        TimelineEvent(1973, 2, "1973 年\nポートエレン製麦所", -0.30),
        TimelineEvent(1989, 2, "1989 年\nアードベッグ再開", 0.28),
        TimelineEvent(2001, 2, "2001 年\nブルックラディ再開", 0.75),
        TimelineEvent(2024, 2, "2024 年\nポートエレン再開", -0.30),
    ]

    fig, ax = plt.subplots(figsize=(11, 6.0), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    ax.set_facecolor(SURFACE_COLOR)

    x_min, x_max = 1760, 2045
    for lane in range(len(lanes)):
        y = len(lanes) - 1 - lane
        ax.hlines(y, x_min, x_max, color=GRID_COLOR, linewidth=2, zorder=1)

    for event in events:
        y = len(lanes) - 1 - event.lane
        color = ACCENT_COLOR if event.lane == 1 else SERIES_COLOR
        ax.plot(event.year, y, "o", markersize=8, color=color, markeredgecolor=SURFACE_COLOR, markeredgewidth=2,
                zorder=3)
        ax.vlines(event.year, y, y + event.offset * 0.55, color=TEXT_SECONDARY, linewidth=0.8, zorder=2)
        va = "bottom" if event.offset > 0 else "top"
        ax.text(event.year, y + event.offset * 0.6, event.label, ha="center", va=va, fontsize=8.5,
                color=TEXT_PRIMARY, linespacing=1.25)

    ax.set_xlim(x_min, x_max)
    ax.set_ylim(-0.85, len(lanes) - 0.05 + 0.25)
    ax.set_yticks(range(len(lanes)))
    ax.set_yticklabels(list(reversed(lanes)), fontsize=10)
    ax.set_xticks(range(1775, 2050, 25))
    ax.tick_params(axis="x", labelsize=9, length=0)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color=GRID_COLOR, linewidth=0.6)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xlabel("年", fontsize=10)

    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_phenol_chart(path: Path) -> None:
    """麦芽のフェノール値の目安を棒グラフに描く。"""
    # (製品・蒸留所, 目安の値, 表示する文字列)
    items = [
        ("ブルックラディ（ブルックラディ銘柄）", 0.0, "ほぼ 0"),
        ("ブナハーブン（標準品）", 2.0, "ほぼ 0（数 ppm 以下）"),
        ("ボウモア", 25.0, "約 25 ppm"),
        ("カリラ", 35.0, "約 30〜35 ppm"),
        ("ラガヴーリン", 35.0, "約 35 ppm"),
        ("アードナホー", 40.0, "約 40 ppm"),
        ("ブルックラディ（ポートシャーロット銘柄）", 40.0, "約 40 ppm"),
        ("ラフロイグ", 45.0, "約 40〜45 ppm"),
        ("キルホーマン（標準品）", 50.0, "約 50 ppm"),
        ("アードベッグ", 55.0, "約 55 ppm"),
        ("ブルックラディ（オクトモア銘柄）", 80.0, "80 ppm 以上（300 ppm 超の例も）"),
    ]
    names = [name for name, _, _ in items]
    values = [value for _, value, _ in items]

    fig, ax = plt.subplots(figsize=(9.5, 5.6), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    ax.set_facecolor(SURFACE_COLOR)

    positions = list(range(len(names)))
    colors = [ACCENT_COLOR if value >= 80 else SERIES_COLOR for value in values]
    ax.barh(positions, values, height=0.6, color=colors, zorder=3)
    for pos, (_, value, text) in zip(positions, items):
        ax.text(value + 1.2, pos, text, va="center", fontsize=9, color=TEXT_PRIMARY)

    ax.set_yticks(positions)
    ax.set_yticklabels(names, fontsize=9.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 125)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("麦芽のフェノール値（ppm）の目安", fontsize=10)
    ax.tick_params(length=0)
    ax.grid(axis="x", color=GRID_COLOR, linewidth=0.6)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)

    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_flavor_map(path: Path) -> None:
    """主な製品の香味の傾向を 2 軸の図に描く。"""
    brands = [
        Brand("ブルックラディ\nザ・クラシック・ラディ", 2.4, 0.6, 0.0, 0.5),
        Brand("ブナハーブン 12 年", 7.6, 1.2, 0.0, 0.5),
        Brand("ボウモア 12 年", 4.8, 4.4, 0.0, 0.5),
        Brand("カリラ 12 年", 2.8, 6.2, 0.0, -0.55),
        Brand("キルホーマン\nマキヤーベイ", 2.6, 8.0, 0.0, 0.5),
        Brand("ポートシャーロット 10 年", 5.4, 7.2, 0.0, -0.55),
        Brand("ラフロイグ 10 年", 6.6, 8.6, 0.6, 0.5),
        Brand("アードベッグ 10 年", 4.6, 9.3, -0.4, 0.5),
        Brand("ラガヴーリン 16 年", 8.6, 7.6, 0.0, -0.55),
        Brand("オクトモア", 8.4, 10.4, 0.0, -0.55),
    ]

    fig, ax = plt.subplots(figsize=(10, 7.4), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    ax.set_facecolor(SURFACE_COLOR)

    ax.scatter([b.body for b in brands], [b.smoky for b in brands], s=80, color=SERIES_COLOR,
               edgecolors=SURFACE_COLOR, linewidths=2, zorder=3)
    for brand in brands:
        va = "bottom" if brand.dy > 0 else "top"
        ax.text(brand.body + brand.dx, brand.smoky + brand.dy * 0.5, brand.name, ha="center", va=va,
                fontsize=9.5, color=TEXT_PRIMARY, linespacing=1.2, zorder=4)

    ax.axhline(5.5, color=GRID_COLOR, linewidth=1, zorder=1)
    ax.axvline(5, color=GRID_COLOR, linewidth=1, zorder=1)
    ax.set_xlim(-0.2, 10.4)
    ax.set_ylim(-0.6, 11.6)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_color(GRID_COLOR)
    ax.set_xlabel("軽快　←　ボディ（味わいの重さ・甘さ）　→　重厚", fontsize=11)
    ax.set_ylabel("穏やか　←　スモーキーさ　→　強い", fontsize=11)

    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_label(path: Path) -> None:
    """ラベルの読み方を説明するための架空のラベルを描く。"""
    scale = 2
    width, height = 600 * scale, 600 * scale
    image = Image.new("RGB", (width, height), SURFACE_COLOR)
    draw = ImageDraw.Draw(image)

    regular = _find_font(FONT_CANDIDATES)
    bold = _find_font(BOLD_FONT_CANDIDATES)

    # ラベルの台紙
    left, top, right, bottom = 70 * scale, 20 * scale, 580 * scale, 580 * scale
    draw.rectangle((left, top, right, bottom), fill="#eef0ea", outline="#3f4a3c", width=3 * scale)
    draw.rectangle((left + 10 * scale, top + 10 * scale, right - 10 * scale, bottom - 10 * scale),
                   outline="#7c8a76", width=1 * scale)

    # (番号, 文字列, 文字の大きさ, 太字かどうか, 縦位置)
    lines = [
        (1, "PORT SAMPLE", 36, True, 80),
        (2, "ISLAY SINGLE MALT SCOTCH WHISKY", 19, True, 160),
        (3, "AGED 10 YEARS", 26, True, 235),
        (4, "HEAVILY PEATED  50 PPM", 17, False, 310),
        (5, "NON CHILL-FILTERED  NATURAL COLOUR", 15, False, 380),
        (6, "MATURED IN EX-BOURBON CASKS", 15, False, 445),
        (7, "700 ml        46 % vol", 18, False, 515),
    ]
    center_x = (left + right) // 2
    for number, text, size, is_bold, y in lines:
        font = ImageFont.truetype(str(bold if is_bold else regular), size * scale)
        draw.text((center_x, y * scale), text, font=font, fill="#1f2a1d", anchor="mm")

        # 番号付きの丸印を左側に置く
        cx, cy, r = 38 * scale, y * scale, 18 * scale
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=SERIES_COLOR)
        number_font = ImageFont.truetype(str(bold), 18 * scale)
        draw.text((cx, cy), str(number), font=number_font, fill=SURFACE_COLOR, anchor="mm")
        draw.line((cx + r, cy, left + 2 * scale, cy), fill=SERIES_COLOR, width=2 * scale)

    image.save(path)


def generate_all(out_dir: Path) -> None:
    """すべての図を out_dir に出力する。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    _setup_matplotlib()
    make_scotch_regions(out_dir / "scotch_regions.png")
    make_islay_map(out_dir / "islay_map.png")
    make_timeline(out_dir / "history_timeline.png")
    make_phenol_chart(out_dir / "phenol_chart.png")
    make_flavor_map(out_dir / "flavor_map.png")
    make_label(out_dir / "label_example.png")


if __name__ == "__main__":
    generate_all(Path(__file__).resolve().parent.parent / "_generated")
