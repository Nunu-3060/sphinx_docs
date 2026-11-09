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
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import Arc, Circle, FancyArrowPatch, Polygon, Rectangle  # noqa: E402

# 色（白い背景の上で読みやすい値）
SERIES_COLOR = "#2a78d6"
ACCENT_COLOR = "#c2410c"
GOOD_COLOR = "#15803d"
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID_COLOR = "#e4e3df"
SURFACE_COLOR = "#ffffff"
FRAME_COLOR = "#2a78d6"
PART_COLOR = "#3f3f3f"
ROAD_COLOR = "#e9e7e1"
ROAD_EDGE = "#a8a49a"
BLIND_COLOR = "#fbd5c5"

# 日本語を表示できるフォント（Windows 標準のフォントを優先順に並べる）
FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/YuGothM.ttc"),
    Path("C:/Windows/Fonts/meiryo.ttc"),
    Path("C:/Windows/Fonts/msgothic.ttc"),
]

DPI = 150

Point = tuple[float, float]


@dataclass(frozen=True)
class TimelineEvent:
    """年表に載せる出来事。"""

    year: int
    label: str
    is_japan: bool
    label_x: float
    height: float


@dataclass(frozen=True)
class BikeType:
    """種類の位置付けマップに載せる自転車の種類。"""

    name: str
    speed: float
    utility: float
    dx: float
    dy: float


@dataclass(frozen=True)
class BikeGeometry:
    """自転車の模式図の各点の座標（単位は mm、右が前）。"""

    rear_axle: Point = (0.0, 340.0)
    front_axle: Point = (1010.0, 340.0)
    bottom_bracket: Point = (420.0, 270.0)
    seat_cluster: Point = (262.0, 790.0)
    head_top: Point = (918.0, 760.0)
    head_bottom: Point = (952.0, 615.0)
    saddle_center: Point = (232.0, 905.0)
    wheel_radius: float = 340.0
    rim_radius: float = 305.0
    chainring_radius: float = 100.0
    sprocket_radius: float = 42.0
    crank_length: float = 170.0


EVENTS: list[TimelineEvent] = [
    TimelineEvent(1817, "ドライジーネ\n（足で地面をける）", False, 1817, 1.0),
    TimelineEvent(1861, "前輪にペダルが付く\n（ミショー型）", False, 1846, 2.1),
    TimelineEvent(1870, "前輪の大きい\nオーディナリー型", False, 1868, 1.0),
    TimelineEvent(1885, "後輪をチェーンで\n駆動する安全型", False, 1886, 3.2),
    TimelineEvent(1888, "空気入りタイヤ\n（ダンロップ）", False, 1898, 1.0),
    TimelineEvent(1930, "フランスで旅行用の\nランドナーが広まる", False, 1930, 2.1),
    TimelineEvent(1970, "標識のある歩道を\n通行できる制度", True, 1964, 1.0),
    TimelineEvent(1993, "電動アシスト\n自転車の発売", True, 1986, 2.1),
    TimelineEvent(2017, "自転車活用\n推進法の施行", True, 2008, 1.0),
    TimelineEvent(2023, "ヘルメット着用の\n努力義務", True, 2019, 3.2),
    TimelineEvent(2026, "交通反則通告制度\n（青切符）", True, 2033, 2.1),
]

BIKE_TYPES: list[BikeType] = [
    BikeType("シティサイクル", 2.0, 8.0, 0.0, 0.45),
    BikeType("電動アシスト自転車", 4.2, 8.6, 0.0, 0.45),
    BikeType("カーゴバイク", 2.6, 9.6, 0.0, -0.6),
    BikeType("ロードバイク", 9.2, 1.6, 0.0, 0.45),
    BikeType("クロスバイク", 6.4, 4.4, 0.0, 0.45),
    BikeType("マウンテンバイク", 4.6, 3.2, 0.0, -0.6),
    BikeType("グラベルバイク", 7.4, 5.8, 0.0, 0.45),
    BikeType("ランドナー", 6.6, 7.4, 0.0, 0.45),
    BikeType("ミニベロ", 4.4, 5.6, 0.0, -0.6),
    BikeType("折りたたみ自転車", 3.2, 4.6, 0.0, -0.6),
]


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


def _new_figure(width: float, height: float) -> tuple[Figure, Axes]:
    """白い背景の図を作る。"""
    fig, ax = plt.subplots(figsize=(width, height), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    ax.set_facecolor(SURFACE_COLOR)
    return fig, ax


def _save(fig: Figure, path: Path) -> None:
    """図を保存して閉じる。"""
    fig.tight_layout()
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def _line(ax: Axes, p: Point, q: Point, color: str = FRAME_COLOR, width: float = 5.0, z: int = 3) -> None:
    """2 点を結ぶ線を引く。"""
    ax.plot([p[0], q[0]], [p[1], q[1]], color=color, linewidth=width, solid_capstyle="round", zorder=z)


def _label(ax: Axes, target: Point, text_pos: Point, text: str, ha: str = "center") -> None:
    """引き出し線付きのラベルを付ける。"""
    ax.annotate(text, xy=target, xytext=text_pos, ha=ha, va="center", fontsize=10, color=TEXT_PRIMARY,
                bbox={"boxstyle": "round,pad=0.15", "facecolor": SURFACE_COLOR, "edgecolor": "none", "alpha": 0.85},
                arrowprops={"arrowstyle": "-", "color": TEXT_SECONDARY, "linewidth": 0.8,
                            "shrinkA": 2, "shrinkB": 0}, zorder=6)


def _draw_wheel(ax: Axes, center: Point, geo: BikeGeometry) -> None:
    """タイヤ、リム、スポーク、ハブを描く。"""
    ax.add_patch(Circle(center, geo.wheel_radius, fill=False, edgecolor=PART_COLOR, linewidth=7, zorder=2))
    ax.add_patch(Circle(center, geo.rim_radius, fill=False, edgecolor="#9a9a9a", linewidth=2, zorder=2))
    for i in range(16):
        angle = math.radians(i * 360 / 16)
        end = (center[0] + geo.rim_radius * math.cos(angle), center[1] + geo.rim_radius * math.sin(angle))
        _line(ax, center, end, color="#b5b5b5", width=0.6, z=1)
    ax.add_patch(Circle(center, 22, facecolor="#9a9a9a", edgecolor=PART_COLOR, linewidth=1, zorder=3))


def _draw_drivetrain(ax: Axes, geo: BikeGeometry) -> Point:
    """チェーンリング、スプロケット、チェーン、クランク、ペダルを描き、ペダルの位置を返す。"""
    bb = geo.bottom_bracket
    rear = geo.rear_axle
    ax.add_patch(Circle(bb, geo.chainring_radius, fill=False, edgecolor=PART_COLOR, linewidth=2.5, zorder=4))
    ax.add_patch(Circle(rear, geo.sprocket_radius, fill=False, edgecolor=PART_COLOR, linewidth=2.5, zorder=4))
    # チェーン（2 つの円の共通外接線で近似する）
    dx = bb[0] - rear[0]
    dy = bb[1] - rear[1]
    dist = math.hypot(dx, dy)
    base = math.atan2(dy, dx)
    offset = math.acos((geo.chainring_radius - geo.sprocket_radius) / dist)
    for sign in (1, -1):
        angle = base + sign * offset
        p = (rear[0] + geo.sprocket_radius * math.cos(angle), rear[1] + geo.sprocket_radius * math.sin(angle))
        q = (bb[0] + geo.chainring_radius * math.cos(angle), bb[1] + geo.chainring_radius * math.sin(angle))
        _line(ax, p, q, color="#6b6b6b", width=1.6, z=4)
    pedal = (bb[0] + geo.crank_length * math.cos(math.radians(-60)),
             bb[1] + geo.crank_length * math.sin(math.radians(-60)))
    _line(ax, bb, pedal, color=PART_COLOR, width=4, z=5)
    ax.add_patch(Rectangle((pedal[0] - 35, pedal[1] - 8), 70, 16, facecolor=PART_COLOR, zorder=5))
    return pedal


def _draw_frame(ax: Axes, geo: BikeGeometry) -> None:
    """フレームとフロントフォーク、サドル、シートポストを描く。"""
    bb = geo.bottom_bracket
    _line(ax, geo.seat_cluster, geo.head_top)  # トップチューブ
    _line(ax, bb, geo.head_bottom)  # ダウンチューブ
    _line(ax, bb, geo.seat_cluster)  # シートチューブ
    _line(ax, geo.seat_cluster, geo.rear_axle, width=3.5)  # シートステー
    _line(ax, bb, geo.rear_axle, width=3.5)  # チェーンステー
    _line(ax, geo.head_bottom, geo.head_top, width=8)  # ヘッドチューブ
    fork_mid = (geo.head_bottom[0] + 30, geo.head_bottom[1] - 150)
    _line(ax, geo.head_bottom, fork_mid, color=PART_COLOR, width=4)
    _line(ax, fork_mid, geo.front_axle, color=PART_COLOR, width=4)
    _line(ax, geo.seat_cluster, (geo.saddle_center[0] + 8, geo.saddle_center[1] - 15), color=PART_COLOR, width=3)
    saddle = Polygon([(geo.saddle_center[0] - 110, geo.saddle_center[1] + 10),
                      (geo.saddle_center[0] + 120, geo.saddle_center[1] + 4),
                      (geo.saddle_center[0] + 120, geo.saddle_center[1] - 6),
                      (geo.saddle_center[0] - 100, geo.saddle_center[1] - 18)],
                     closed=True, facecolor=PART_COLOR, zorder=5)
    ax.add_patch(saddle)


def _finish_bike_axes(ax: Axes, note: str) -> None:
    """自転車の模式図の軸を整える。"""
    ax.text(505, -95, note, ha="center", fontsize=8, color=TEXT_SECONDARY)
    ax.set_xlim(-860, 1860)
    ax.set_ylim(-130, 1180)
    ax.set_aspect("equal")
    ax.axis("off")


def make_bicycle_parts(path: Path) -> None:
    """スポーツ車（クロスバイク）を例に、各部の名称を示す模式図を描く。"""
    geo = BikeGeometry()
    fig, ax = _new_figure(11, 5.6)
    _draw_wheel(ax, geo.rear_axle, geo)
    _draw_wheel(ax, geo.front_axle, geo)
    _draw_frame(ax, geo)
    pedal = _draw_drivetrain(ax, geo)
    # ステムとフラットハンドル
    stem_end = (985.0, 815.0)
    _line(ax, geo.head_top, (geo.head_top[0] - 8, geo.head_top[1] + 40), color=PART_COLOR, width=4)
    _line(ax, (geo.head_top[0] - 8, geo.head_top[1] + 40), stem_end, color=PART_COLOR, width=4)
    ax.add_patch(Circle(stem_end, 16, facecolor=PART_COLOR, zorder=5))
    _line(ax, stem_end, (900, 850), color=PART_COLOR, width=3)
    # ブレーキ（前後のリムブレーキを簡略に描く）
    front_brake = (geo.front_axle[0] - 20, geo.front_axle[1] + geo.wheel_radius + 22)
    ax.add_patch(Rectangle((front_brake[0] - 18, front_brake[1] - 30), 36, 40, facecolor=ACCENT_COLOR, zorder=5))
    # リアディレイラー
    derailleur = (geo.rear_axle[0] + 10, geo.rear_axle[1] - 90)
    ax.add_patch(Rectangle((derailleur[0] - 20, derailleur[1] - 30), 40, 60, facecolor=ACCENT_COLOR, zorder=5))

    bb = geo.bottom_bracket
    rear = geo.rear_axle
    front = geo.front_axle
    labels: list[tuple[Point, Point, str, str]] = [
        (((geo.seat_cluster[0] + geo.head_top[0]) / 2, (geo.seat_cluster[1] + geo.head_top[1]) / 2 + 5),
         (600, 1010), "トップチューブ", "center"),
        (((bb[0] + geo.head_bottom[0]) / 2, (bb[1] + geo.head_bottom[1]) / 2), (760, 200), "ダウンチューブ", "left"),
        ((330, 560), (480, 700), "シートチューブ", "left"),
        ((bb[0] + geo.chainring_radius * math.cos(math.radians(60)),
          bb[1] + geo.chainring_radius * math.sin(math.radians(60))), (560, 520), "チェーンリング", "left"),
        (((geo.seat_cluster[0] + rear[0]) / 2, (geo.seat_cluster[1] + rear[1]) / 2), (-400, 760), "シートステー",
         "right"),
        ((geo.saddle_center[0] - 80, geo.saddle_center[1]), (-400, 1010), "サドル", "right"),
        ((250, 845), (-400, 890), "シートポスト", "right"),
        ((rear[0] - geo.sprocket_radius, rear[1] + 10), (-400, 560), "スプロケット", "right"),
        ((120, 330), (-400, 440), "チェーン", "right"),
        (((bb[0] + rear[0]) / 2, (bb[1] + rear[1]) / 2), (-400, 300), "チェーンステー", "right"),
        ((derailleur[0] - 20, derailleur[1] - 10), (-400, 140), "リアディレイラー（変速機）", "right"),
        ((930, 845), (1400, 1010), "ハンドル・ステム", "left"),
        ((936, 700), (1400, 880), "ヘッドチューブ", "left"),
        ((front_brake[0] + 18, front_brake[1]), (1400, 760), "ブレーキ", "left"),
        ((972, 500), (1400, 640), "フロントフォーク", "left"),
        ((front[0] + 160, front[1] + 70), (1400, 520), "スポーク", "left"),
        ((front[0] + 20, front[1]), (1400, 400), "ハブ", "left"),
        ((front[0] + geo.rim_radius * math.cos(math.radians(-35)),
          front[1] + geo.rim_radius * math.sin(math.radians(-35))), (1400, 230), "リム", "left"),
        ((front[0] + geo.wheel_radius * math.cos(math.radians(-55)),
          front[1] + geo.wheel_radius * math.sin(math.radians(-55))), (1400, 70), "タイヤ", "left"),
        ((pedal[0] + 30, pedal[1]), (760, 20), "ペダル", "left"),
        (((bb[0] + pedal[0]) / 2 - 5, (bb[1] + pedal[1]) / 2), (330, -20), "クランク", "right"),
    ]
    for target, text_pos, text, ha in labels:
        _label(ax, target, text_pos, text, ha)
    _finish_bike_axes(ax, "クロスバイクを例にした模式図。部品の形や比率は実際とは異なる。")
    _save(fig, path)


def make_randonneur(path: Path) -> None:
    """ランドナーの特徴的な装備を示す模式図を描く。"""
    geo = BikeGeometry(rear_axle=(0.0, 330.0), front_axle=(1020.0, 330.0), wheel_radius=330.0, rim_radius=295.0)
    fig, ax = _new_figure(11, 5.6)
    _draw_wheel(ax, geo.rear_axle, geo)
    _draw_wheel(ax, geo.front_axle, geo)
    # 泥よけ
    for center, start, end in ((geo.rear_axle, 15, 200), (geo.front_axle, -30, 165)):
        ax.add_patch(Arc(center, 2 * geo.wheel_radius + 70, 2 * geo.wheel_radius + 70, theta1=start, theta2=end,
                         edgecolor="#8a8a8a", linewidth=4, zorder=3))
    _draw_frame(ax, geo)
    _draw_drivetrain(ax, geo)
    # ドロップハンドル（ランドナーバー）
    stem_end = (990.0, 830.0)
    _line(ax, geo.head_top, (geo.head_top[0] - 8, geo.head_top[1] + 45), color=PART_COLOR, width=4)
    _line(ax, (geo.head_top[0] - 8, geo.head_top[1] + 45), stem_end, color=PART_COLOR, width=4)
    ax.add_patch(Arc((1000, 765), 130, 130, theta1=-90, theta2=90, edgecolor=PART_COLOR, linewidth=4, zorder=5))
    _line(ax, (1000, 700), (950, 712), color=PART_COLOR, width=4)
    # フロントキャリアとフロントバッグ（ハンドルの前に載せる）
    _line(ax, (1080, 700), (1240, 700), color=PART_COLOR, width=3)
    _line(ax, (1240, 700), geo.front_axle, color=PART_COLOR, width=2)
    ax.add_patch(Rectangle((1080, 705), 160, 150, facecolor="#c9a46a", edgecolor="#8a6a3a", linewidth=1.5,
                           zorder=4))
    # リアキャリアとサイドバッグ
    _line(ax, (-120, 700), (230, 720), color=PART_COLOR, width=3)
    _line(ax, (-120, 700), geo.rear_axle, color=PART_COLOR, width=2)
    ax.add_patch(Rectangle((-200, 420), 230, 260, facecolor="#7a9cc6", edgecolor="#4a6c96", linewidth=1.5,
                           zorder=4, alpha=0.9))
    # ライトとハブダイナモ（前輪のハブに組み込んだ発電機）
    ax.add_patch(Rectangle((1170, 595), 70, 45, facecolor="#f5d76e", edgecolor=PART_COLOR, linewidth=1, zorder=5))
    ax.add_patch(Circle(geo.front_axle, 34, facecolor=ACCENT_COLOR, edgecolor=PART_COLOR, linewidth=1, zorder=5))
    # ボトル
    ax.add_patch(Rectangle((560, 400), 60, 170, angle=-25, facecolor="#9fd3c7", edgecolor=PART_COLOR, zorder=5))
    front = geo.front_axle
    rear = geo.rear_axle
    labels: list[tuple[Point, Point, str, str]] = [
        ((1160, 860), (1160, 1060), "フロントバッグ", "center"),
        ((990, 840), (820, 1060), "ドロップハンドル", "center"),
        ((590, 480), (520, 1060), "ボトル", "center"),
        ((1240, 700), (1430, 800), "フロントキャリア", "left"),
        ((1240, 618), (1430, 660), "ライト", "left"),
        ((front[0] + 30, front[1]), (1430, 480), "ハブダイナモ（発電機）", "left"),
        ((front[0] + 365 * math.cos(math.radians(-20)), front[1] + 365 * math.sin(math.radians(-20))),
         (1430, 260), "泥よけ", "left"),
        ((front[0] + 330 * math.cos(math.radians(-55)), front[1] + 330 * math.sin(math.radians(-55))),
         (1430, 60), "650A・650B などの\nやや太いタイヤ", "left"),
        ((100, 712), (-420, 900), "リアキャリア", "right"),
        ((-90, 600), (-420, 640), "サイドバッグ\n（パニアバッグ）", "right"),
        ((rear[0] + 365 * math.cos(math.radians(190)), rear[1] + 365 * math.sin(math.radians(190))),
         (-420, 260), "泥よけ", "right"),
    ]
    for target, text_pos, text, ha in labels:
        _label(ax, target, text_pos, text, ha)
    ax.set_title("ランドナーの主な特徴（装備の一例）", fontsize=12, color=TEXT_PRIMARY)
    _finish_bike_axes(ax, "装備の組み合わせは自転車ごとに異なる。部品の形や比率は実際とは異なる。")
    _save(fig, path)


def make_timeline(path: Path) -> None:
    """自転車の歴史の年表を描く。"""
    fig, ax = _new_figure(11, 4.8)
    start, end = 1795, 2050
    ax.plot([start, end], [0, 0], color=TEXT_SECONDARY, linewidth=1.5, zorder=1)
    for decade in range(1800, 2040, 50):
        ax.plot([decade, decade], [-0.08, 0.08], color=TEXT_SECONDARY, linewidth=1)
        ax.text(decade, -0.32, f"{decade} 年", ha="center", fontsize=8, color=TEXT_SECONDARY)
    for event in EVENTS:
        height = event.height
        color = ACCENT_COLOR if event.is_japan else SERIES_COLOR
        sign = -1 if event.is_japan else 1
        y = sign * height
        ax.plot([event.year, event.label_x], [0, y - sign * 0.45], color=color, linewidth=1, zorder=1)
        ax.scatter([event.year], [0], s=28, color=color, zorder=3)
        ax.text(event.label_x, y, f"{event.year} 年\n{event.label}", ha="center", va="center", fontsize=8,
                color=TEXT_PRIMARY, bbox={"boxstyle": "round,pad=0.3", "facecolor": SURFACE_COLOR,
                                          "edgecolor": color, "linewidth": 1})
    ax.text(1797, 3.6, "上段：世界の出来事", fontsize=9, color=SERIES_COLOR)
    ax.text(1797, -3.6, "下段：日本の出来事", fontsize=9, color=ACCENT_COLOR)
    ax.set_xlim(start - 5, end)
    ax.set_ylim(-4.0, 4.0)
    ax.axis("off")
    _save(fig, path)


def make_gear_development(path: Path) -> None:
    """ギアの組み合わせとペダル 1 回転で進む距離のグラフを描く。"""
    circumference = 2.136  # 700×28C のタイヤの周長（m）
    sprockets = [11, 12, 13, 14, 15, 17, 19, 21, 24, 28, 32]
    fig, ax = _new_figure(9, 5.2)
    for teeth, color, marker in ((50, SERIES_COLOR, "o"), (34, ACCENT_COLOR, "s")):
        distances = [teeth / s * circumference for s in sprockets]
        ax.plot(sprockets, distances, color=color, marker=marker, linewidth=2, label=f"前のギア {teeth} 枚")
        ax.text(sprockets[-1] + 0.4, distances[-1], f"{distances[-1]:.1f} m", va="center", fontsize=9, color=color)
        ax.text(sprockets[0] - 0.4, distances[0], f"{distances[0]:.1f} m", va="center", ha="right", fontsize=9,
                color=color)
    city = 33 / 14 * 2.155  # 27 インチのシティサイクル（前 33 枚、後ろ 14 枚）の例
    ax.axhline(city, color=TEXT_SECONDARY, linestyle="--", linewidth=1)
    ax.text(25.0, city + 0.25, f"変速なしのシティサイクルの例（約 {city:.1f} m）", fontsize=9, color=TEXT_SECONDARY)
    ax.set_xlabel("後ろのギア（スプロケット）の歯数")
    ax.set_ylabel("ペダル 1 回転で進む距離（m）")
    ax.set_xticks(sprockets)
    ax.set_xlim(9, 34.5)
    ax.set_ylim(0, 10.8)
    ax.grid(color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="upper right")
    ax.set_title("ペダル 1 回転で進む距離（700×28C のタイヤ、周長 2,136 mm の場合）", fontsize=11)
    _save(fig, path)


def make_type_map(path: Path) -> None:
    """自転車の種類の位置付けを 2 軸のマップに描く。"""
    fig, ax = _new_figure(9, 6.4)
    for bike in BIKE_TYPES:
        is_randonneur = bike.name == "ランドナー"
        color = ACCENT_COLOR if is_randonneur else SERIES_COLOR
        ax.scatter([bike.speed], [bike.utility], s=90, color=color, zorder=3)
        ax.text(bike.speed + bike.dx, bike.utility + bike.dy, bike.name, ha="center", va="center", fontsize=10,
                color=TEXT_PRIMARY)
    ax.set_xlabel("← ゆっくり・気軽　　　舗装路を速く・遠くへ →")
    ax.set_ylabel("← 身軽　　　荷物・日常の使いやすさ →")
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 10.6)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.axhline(5.3, color=GRID_COLOR, linewidth=1, zorder=1)
    ax.axvline(5.3, color=GRID_COLOR, linewidth=1, zorder=1)
    ax.text(10.3, 0.3, "位置は一般的な傾向を示す目安であり、同じ種類でも製品によって大きく異なる。", ha="right",
            fontsize=8, color=TEXT_SECONDARY)
    _save(fig, path)


def _draw_crossroad(ax: Axes, half: float) -> None:
    """十字路の路面を描く。half は道路の幅の半分（中央線から歩道の縁まで）。"""
    ax.add_patch(Rectangle((-10, -half), 20, 2 * half, facecolor=ROAD_COLOR, edgecolor="none", zorder=0))
    ax.add_patch(Rectangle((-half, -10), 2 * half, 20, facecolor=ROAD_COLOR, edgecolor="none", zorder=0))
    for sign_x in (1, -1):
        for sign_y in (1, -1):
            ax.plot([sign_x * half, sign_x * half], [sign_y * half, sign_y * 10], color=ROAD_EDGE, linewidth=1)
            ax.plot([sign_x * half, sign_x * 10], [sign_y * half, sign_y * half], color=ROAD_EDGE, linewidth=1)
    for x0, y0, x1, y1 in ((0, -10, 0, -half), (0, half, 0, 10), (-10, 0, -half, 0), (half, 0, 10, 0)):
        ax.plot([x0, x1], [y0, y1], color="#ffffff", linewidth=2, linestyle=(0, (4, 3)), zorder=1)
    ax.set_xlim(-10, 10)
    ax.set_ylim(-10, 10)
    ax.set_aspect("equal")
    ax.axis("off")


def _arrow(ax: Axes, start: Point, end: Point, color: str, style: str = "-", rad: float = 0.0,
           head: bool = True) -> None:
    """矢印（または線）を描く。rad を指定すると弧になる。"""
    arrow = FancyArrowPatch(start, end, arrowstyle="-|>" if head else "-", mutation_scale=14, color=color,
                            linewidth=2.2, linestyle=style, connectionstyle=f"arc3,rad={rad}", zorder=4)
    ax.add_patch(arrow)


def _north_mark(ax: Axes) -> None:
    """方位記号（北）を描く。"""
    ax.annotate("北", xy=(8.6, 9.6), xytext=(8.6, 7.8), ha="center", fontsize=9, color=TEXT_SECONDARY,
                arrowprops={"arrowstyle": "-|>", "color": TEXT_SECONDARY})


def make_two_step_right_turn(path: Path) -> None:
    """自転車の二段階右折の通り方を描く（左側通行、上が北）。"""
    fig, axes = plt.subplots(1, 2, figsize=(10, 5.4), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    ax_bike, ax_car = axes
    for ax in axes:
        ax.set_facecolor(SURFACE_COLOR)
        _draw_crossroad(ax, 3.0)
        _north_mark(ax)
    # 自転車：北へ向かう車線（西側）の左側端を直進し、交差点の向こう側で向きを変えて東へ直進する
    corner = (-2.5, 2.5)
    _arrow(ax_bike, (-2.5, -9.5), corner, SERIES_COLOR)
    _arrow(ax_bike, corner, (9.5, 2.5), SERIES_COLOR)
    ax_bike.add_patch(Circle(corner, 0.55, facecolor=ACCENT_COLOR, zorder=5))
    ax_bike.text(-9.6, -6.0, "① 交差点の左側端を\n　 まっすぐ進む", fontsize=9, color=TEXT_PRIMARY)
    ax_bike.text(-9.6, 5.2, "② 向こう側で止まり、\n　 東を向いて\n　 信号を待つ", fontsize=9, color=TEXT_PRIMARY)
    ax_bike.text(3.6, 3.6, "③ まっすぐ進む", fontsize=9, color=TEXT_PRIMARY)
    ax_bike.set_title("自転車（二段階右折）", fontsize=11, color=SERIES_COLOR)
    # 自動車：中央線に寄り、交差点の中心のすぐ内側を通って右折する
    _arrow(ax_car, (-1.0, -9.5), (-1.0, -1.2), TEXT_SECONDARY, head=False)
    _arrow(ax_car, (-1.0, -1.2), (9.5, 1.5), TEXT_SECONDARY, rad=-0.45)
    ax_car.text(-9.6, -6.0, "自動車は中央線に寄り、\n交差点の中心のすぐ内側を\n通って右折する", fontsize=9,
                color=TEXT_PRIMARY)
    ax_car.text(-9.6, 5.2, "自転車はこの通り方\n（小回りの右折）を\nしてはいけない", fontsize=9, color=ACCENT_COLOR)
    ax_car.set_title("参考：自動車の右折", fontsize=11, color=TEXT_SECONDARY)
    fig.text(0.5, 0.02, "左側通行の道路を南から北へ進み、東へ曲がる場合の模式図。", ha="center", fontsize=8,
             color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_left_turn_blind_spot(path: Path) -> None:
    """左折する大型車の死角と内輪差の危険を描く（上から見た図、左側通行）。"""
    fig, ax = _new_figure(8, 6.6)
    _draw_crossroad(ax, 4.0)
    _north_mark(ax)
    # 死角（運転席から見えにくい範囲）。運転席は右前にあるため、左側と左前が見えにくい。
    blind = Polygon([(-2.6, -2.0), (-4.0, -2.0), (-4.0, -9.6), (-2.6, -9.6)], closed=True, facecolor=BLIND_COLOR,
                    edgecolor=ACCENT_COLOR, linewidth=1, linestyle="--", zorder=1)
    ax.add_patch(blind)
    blind_front = Polygon([(-2.6, -3.4), (-0.6, -3.4), (-0.6, -2.0), (-2.6, -2.0)], closed=True,
                          facecolor=BLIND_COLOR, edgecolor=ACCENT_COLOR, linewidth=1, linestyle="--", zorder=1)
    ax.add_patch(blind_front)
    # 大型車（北へ向かう車線を進み、これから西へ左折する）
    ax.add_patch(Rectangle((-2.6, -9.6), 2.0, 6.2, facecolor="#5b6b7a", edgecolor=PART_COLOR, zorder=4))
    ax.add_patch(Rectangle((-2.6, -4.0), 2.0, 0.6, facecolor="#9fb3c8", zorder=5))
    ax.text(-1.6, -7.0, "大型車", ha="center", va="center", fontsize=9, color=SURFACE_COLOR, rotation=90, zorder=6)
    # 前輪と後輪の通り道（後輪は前輪より内側を通る）
    _arrow(ax, (-2.3, -3.6), (-9.6, -2.0), TEXT_SECONDARY, rad=-0.3)
    _arrow(ax, (-2.4, -9.0), (-9.6, -3.2), ACCENT_COLOR, style="--", rad=-0.35, head=False)
    # 大型車の左側を直進しようとする自転車
    bike = (-3.4, -6.0)
    ax.add_patch(Circle(bike, 0.4, facecolor=SERIES_COLOR, zorder=5))
    _arrow(ax, (bike[0], bike[1] + 0.5), (bike[0], bike[1] + 3.0), SERIES_COLOR)
    # 説明
    ax.text(0.6, -6.2, "大型車の左側を直進しようとする\n自転車（青）は、死角に入るうえ、\n"
            "内側を通る後輪に巻き込まれる\nおそれがある", fontsize=9, color=TEXT_PRIMARY,
            bbox={"boxstyle": "round,pad=0.4", "facecolor": SURFACE_COLOR, "edgecolor": SERIES_COLOR})
    ax.text(0.6, 5.0, "赤い網かけ：運転席から見えにくい範囲（死角）\n灰色の矢印：前輪の通り道\n"
            "赤い破線：後輪の通り道（前輪より内側を通る。\n　　　　　 この差を内輪差という）", fontsize=9,
            color=TEXT_PRIMARY,
            bbox={"boxstyle": "round,pad=0.4", "facecolor": SURFACE_COLOR, "edgecolor": GRID_COLOR})
    fig.text(0.5, 0.02, "左側通行の道路で、南から来た大型車が西へ左折する場合の模式図。死角の範囲は車種によって異なる。",
             ha="center", fontsize=8, color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def _draw_leg(ax: Axes, hip: Point, pedal: Point, thigh: float, shin: float, color: str) -> float:
    """腰とペダルの位置から脚を描き、膝の角度（度）を返す。届かない場合は脚を伸ばした状態で描く。"""
    dx = pedal[0] - hip[0]
    dy = pedal[1] - hip[1]
    dist = math.hypot(dx, dy)
    reach = min(dist, thigh + shin - 1e-6)
    cos_hip = (thigh ** 2 + reach ** 2 - shin ** 2) / (2 * thigh * reach)
    hip_angle = math.atan2(dy, dx) + math.acos(max(-1.0, min(1.0, cos_hip)))
    knee = (hip[0] + thigh * math.cos(hip_angle), hip[1] + thigh * math.sin(hip_angle))
    direction = math.atan2(dy, dx)
    foot = (hip[0] + reach * math.cos(direction), hip[1] + reach * math.sin(direction))
    _line(ax, hip, knee, color=color, width=6, z=5)
    _line(ax, knee, foot, color=color, width=6, z=5)
    ax.add_patch(Circle(knee, 9, facecolor=SURFACE_COLOR, edgecolor=color, linewidth=2, zorder=6))
    cos_knee = (thigh ** 2 + shin ** 2 - reach ** 2) / (2 * thigh * shin)
    return math.degrees(math.acos(max(-1.0, min(1.0, cos_knee))))


def make_saddle_height(path: Path) -> None:
    """サドルの高さによる脚の伸び方の違いを描く。"""
    cases = [("低すぎる", -150.0, ACCENT_COLOR, "膝が大きく曲がり、\n膝を痛めやすく疲れやすい"),
             ("目安", -10.0, GOOD_COLOR, "ペダルが一番下のとき、\n膝が軽く曲がる程度"),
             ("高すぎる", 90.0, ACCENT_COLOR, "脚が伸び切り、腰が\n左右に揺れる。足も\n地面に着きにくい")]
    fig, axes = plt.subplots(1, 3, figsize=(10, 4.8), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    bb = (0.0, 0.0)
    crank = 170.0
    pedal = (bb[0] + 40.0, bb[1] - crank)
    for ax, (title, lift, color, note) in zip(axes, cases):
        ax.set_facecolor(SURFACE_COLOR)
        seat = (bb[0] - 190.0, bb[1] + 540.0 + lift)
        _line(ax, bb, (bb[0] - 110.0, bb[1] + 360.0), color=FRAME_COLOR, width=5, z=2)
        _line(ax, (bb[0] - 110.0, bb[1] + 360.0), (seat[0] + 25.0, seat[1] - 20.0), color=PART_COLOR, width=3, z=2)
        ax.add_patch(Polygon([(seat[0] - 110, seat[1] + 5), (seat[0] + 120, seat[1] + 5),
                              (seat[0] + 120, seat[1] - 12), (seat[0] - 100, seat[1] - 22)],
                             closed=True, facecolor=PART_COLOR, zorder=3))
        ax.add_patch(Circle(bb, 90, fill=False, edgecolor=PART_COLOR, linewidth=2, zorder=3))
        _line(ax, bb, pedal, color=PART_COLOR, width=4, z=3)
        hip = (seat[0], seat[1] + 40.0)
        angle = _draw_leg(ax, hip, pedal, 420.0, 400.0, color)
        _line(ax, hip, (hip[0] + 120.0, hip[1] + 380.0), color=color, width=6, z=5)
        ax.add_patch(Circle((hip[0] + 150.0, hip[1] + 470.0), 70, facecolor=SURFACE_COLOR, edgecolor=color,
                            linewidth=2, zorder=5))
        ax.text(0, -330, f"膝の角度 約 {angle:.0f} 度", ha="center", fontsize=9, color=TEXT_SECONDARY)
        ax.text(0, -470, note, ha="center", va="top", fontsize=9, color=TEXT_PRIMARY)
        ax.set_title(title, fontsize=12, color=color)
        ax.set_xlim(-500, 500)
        ax.set_ylim(-700, 1350)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.text(0.5, 0.02, "ペダルが一番下にあるときの脚の様子の模式図。膝の角度は図の上での値で、目安を示すにとどまる。",
             ha="center", fontsize=8, color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def generate_all(out_dir: Path) -> None:
    """すべての図を out_dir に出力する。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    _setup_matplotlib()
    make_timeline(out_dir / "history_timeline.png")
    make_bicycle_parts(out_dir / "bicycle_parts.png")
    make_gear_development(out_dir / "gear_development.png")
    make_type_map(out_dir / "type_map.png")
    make_randonneur(out_dir / "randonneur.png")
    make_two_step_right_turn(out_dir / "two_step_right_turn.png")
    make_left_turn_blind_spot(out_dir / "left_turn_blind_spot.png")
    make_saddle_height(out_dir / "saddle_height.png")


if __name__ == "__main__":
    generate_all(Path(__file__).resolve().parent.parent / "_generated")
