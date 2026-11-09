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
from matplotlib.patches import Arc, Circle, FancyBboxPatch, Polygon, Rectangle  # noqa: E402

# 色（白い背景の上で読みやすい値）
SERIES_COLORS = ["#2a78d6", "#c2410c", "#15803d"]
FRAME_COLOR = "#2a78d6"
ACCENT_COLOR = "#c2410c"
BAG_COLOR = "#b45309"
BAG_FILL = "#f3dfc1"
HIGHLIGHT_COLOR = "#c2410c"
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID_COLOR = "#e4e3df"
SURFACE_COLOR = "#ffffff"
PART_COLOR = "#3f3f3f"
FENDER_COLOR = "#8a8a8a"
FRANCE_COLOR = "#2a78d6"
JAPAN_COLOR = "#c2410c"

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
    """位置付けの図に載せる自転車の種類。"""

    name: str
    speed: float
    load: float
    dx: float
    dy: float
    is_main: bool = False


@dataclass(frozen=True)
class BikeGeometry:
    """ランドナーの模式図の各点の座標（単位は mm、右が前）。

    650B×42 のタイヤを想定し、タイヤの半径を 334 mm とした。
    """

    rear_axle: Point = (0.0, 334.0)
    front_axle: Point = (1060.0, 334.0)
    bottom_bracket: Point = (430.0, 265.0)
    seat_cluster: Point = (262.0, 880.0)
    head_top: Point = (915.0, 900.0)
    head_bottom: Point = (950.0, 760.0)
    saddle_center: Point = (232.0, 1000.0)
    wheel_radius: float = 334.0
    rim_radius: float = 292.0
    chainring_radius: float = 95.0
    sprocket_radius: float = 45.0
    crank_length: float = 170.0


EVENTS: list[TimelineEvent] = [
    TimelineEvent(1891, "1891 年\nパリ・ブレスト・パリ\n（長距離走行）が始まる", False, 1897, 1.2),
    TimelineEvent(1934, "1934〜1949 年\n技術コンクール", False, 1926, 2.6),
    TimelineEvent(1946, "1940 年代\n旅行車の様式が\nほぼ完成する", False, 1955, 1.2),
    TimelineEvent(1965, "1960 年代中ごろ〜\n1970 年代\nサイクリングブーム、\n量産ランドナー", True, 1958, 1.3),
    TimelineEvent(1970, "1970 年\n自転車道の整備等に\n関する法律", True, 1980, 2.9),
    TimelineEvent(1985, "1980 年代〜\nマウンテンバイクの\n流行で少数派に", True, 1996, 1.3),
    TimelineEvent(2005, "2000 年代〜\n650B の再評価、\nネオランドナー", True, 2012, 2.9),
    TimelineEvent(2015, "2010 年代〜\nグラベルバイク、\nバイクパッキング", True, 2032, 1.3),
]

BIKE_TYPES: list[BikeType] = [
    BikeType("ロードバイク", 9.3, 1.3, 0.0, 0.5),
    BikeType("スポルティーフ", 7.8, 3.6, 0.0, 0.5),
    BikeType("ランドナー", 6.0, 6.2, 0.0, 0.55, True),
    BikeType("キャンピング車", 3.6, 9.0, 0.0, 0.5),
    BikeType("グラベルバイク", 6.8, 4.6, 0.0, 0.5),
    BikeType("クロスバイク", 6.6, 2.4, 0.0, -0.7),
    BikeType("シティサイクル", 2.2, 4.6, 0.0, 0.5),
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


def _label(ax: Axes, target: Point, text_pos: Point, text: str, ha: str = "center", size: float = 10) -> None:
    """引き出し線付きのラベルを付ける。"""
    ax.annotate(text, xy=target, xytext=text_pos, ha=ha, va="center", fontsize=size, color=TEXT_PRIMARY,
                bbox={"boxstyle": "round,pad=0.15", "facecolor": SURFACE_COLOR, "edgecolor": "none", "alpha": 0.85},
                arrowprops={"arrowstyle": "-", "color": TEXT_SECONDARY, "linewidth": 0.8,
                            "shrinkA": 2, "shrinkB": 0}, zorder=8)


def _box(ax: Axes, x: float, y: float, w: float, h: float, highlight: bool = False) -> None:
    """バッグを角の丸い箱で描く。"""
    edge = HIGHLIGHT_COLOR if highlight else BAG_COLOR
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=18", facecolor=BAG_FILL,
                                edgecolor=edge, linewidth=2.2 if highlight else 1.5, zorder=6))


def _draw_wheel(ax: Axes, center: Point, geo: BikeGeometry, fender: bool = True) -> None:
    """タイヤ、リム、スポーク、ハブ、泥よけを描く。"""
    ax.add_patch(Circle(center, geo.wheel_radius - 14, fill=False, edgecolor=PART_COLOR, linewidth=9, zorder=2))
    ax.add_patch(Circle(center, geo.rim_radius, fill=False, edgecolor="#9a9a9a", linewidth=2, zorder=2))
    for i in range(18):
        angle = math.radians(i * 360 / 18)
        end = (center[0] + geo.rim_radius * math.cos(angle), center[1] + geo.rim_radius * math.sin(angle))
        _line(ax, center, end, color="#b5b5b5", width=0.6, z=1)
    ax.add_patch(Circle(center, 24, facecolor="#9a9a9a", edgecolor=PART_COLOR, linewidth=1, zorder=3))
    if fender:
        radius = geo.wheel_radius + 22
        ax.add_patch(Arc(center, 2 * radius, 2 * radius, theta1=-15, theta2=195, color=FENDER_COLOR,
                         linewidth=4, zorder=2))


def _draw_drivetrain(ax: Axes, geo: BikeGeometry) -> None:
    """チェーンリング、スプロケット、チェーン、クランク、ペダルを描く。"""
    bb = geo.bottom_bracket
    rear = geo.rear_axle
    ax.add_patch(Circle(bb, geo.chainring_radius, fill=False, edgecolor=PART_COLOR, linewidth=2.5, zorder=4))
    ax.add_patch(Circle(bb, geo.chainring_radius * 0.7, fill=False, edgecolor=PART_COLOR, linewidth=1.2, zorder=4))
    ax.add_patch(Circle(rear, geo.sprocket_radius, fill=False, edgecolor=PART_COLOR, linewidth=2.5, zorder=4))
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


def _draw_frame(ax: Axes, geo: BikeGeometry) -> None:
    """フレーム、ラグ、フロントフォーク、サドル、シートポストを描く。"""
    bb = geo.bottom_bracket
    _line(ax, geo.seat_cluster, geo.head_top)  # トップチューブ
    _line(ax, bb, geo.head_bottom)  # ダウンチューブ
    _line(ax, bb, geo.seat_cluster)  # シートチューブ
    _line(ax, geo.seat_cluster, geo.rear_axle, width=3.5)  # シートステー
    _line(ax, bb, geo.rear_axle, width=3.5)  # チェーンステー
    _line(ax, geo.head_bottom, geo.head_top, width=9)  # ヘッドチューブ
    for joint in (geo.seat_cluster, geo.head_top, geo.head_bottom, bb):
        ax.add_patch(Circle(joint, 20, facecolor=FRAME_COLOR, edgecolor="#1d4f8f", linewidth=1.5, zorder=4))
    # フォーク（先端を前に曲げてオフセットを付ける）
    fork_mid = (geo.head_bottom[0] + 75, geo.head_bottom[1] - 300)
    _line(ax, geo.head_bottom, fork_mid, color=PART_COLOR, width=4)
    _line(ax, fork_mid, geo.front_axle, color=PART_COLOR, width=4)
    _line(ax, geo.seat_cluster, (geo.saddle_center[0] + 8, geo.saddle_center[1] - 15), color=PART_COLOR, width=3)
    saddle = Polygon([(geo.saddle_center[0] - 110, geo.saddle_center[1] + 10),
                      (geo.saddle_center[0] + 120, geo.saddle_center[1] + 4),
                      (geo.saddle_center[0] + 120, geo.saddle_center[1] - 6),
                      (geo.saddle_center[0] - 100, geo.saddle_center[1] - 18)],
                     closed=True, facecolor=PART_COLOR, zorder=5)
    ax.add_patch(saddle)


def _draw_randonneur_bar(ax: Axes, geo: BikeGeometry) -> Point:
    """スレッドステムとランドナーバーを横から見た形で描き、ハンドルの先端の位置を返す。"""
    stem_top = (geo.head_top[0] - 10, geo.head_top[1] + 70)
    stem_end = (stem_top[0] + 85, stem_top[1] + 5)
    _line(ax, geo.head_top, stem_top, color="#9a9a9a", width=4, z=5)
    _line(ax, stem_top, stem_end, color="#9a9a9a", width=4, z=5)
    # 前に出てから下に曲がり、後ろへ戻る形
    t_values = [i / 20 for i in range(21)]
    xs = [stem_end[0] + 95 * math.sin(math.pi * t) for t in t_values]
    ys = [stem_end[1] + 10 * (1 - t) - 140 * t for t in t_values]
    ax.plot(xs, ys, color=PART_COLOR, linewidth=4, solid_capstyle="round", zorder=5)
    lever = (stem_end[0] + 92, stem_end[1] - 50)
    ax.add_patch(Rectangle((lever[0] - 10, lever[1] - 30), 22, 55, facecolor=ACCENT_COLOR, zorder=6))
    return stem_end


def _finish_bike_axes(ax: Axes, note: str) -> None:
    """自転車の模式図の軸を整える。"""
    ax.text(530, -95, note, ha="center", fontsize=8, color=TEXT_SECONDARY)
    ax.set_xlim(-880, 1940)
    ax.set_ylim(-130, 1270)
    ax.set_aspect("equal")
    ax.axis("off")


def make_randonneur_parts(path: Path) -> None:
    """ランドナーの各部の名称を示す模式図を描く。"""
    geo = BikeGeometry()
    fig, ax = _new_figure(11, 5.8)
    _draw_wheel(ax, geo.rear_axle, geo)
    _draw_wheel(ax, geo.front_axle, geo)
    _draw_frame(ax, geo)
    _draw_drivetrain(ax, geo)
    stem_end = _draw_randonneur_bar(ax, geo)
    front = geo.front_axle
    rear = geo.rear_axle
    bb = geo.bottom_bracket
    # フロントキャリアとフロントバッグ
    rack_y = 820.0
    _line(ax, (1000, rack_y), (1290, rack_y), color=PART_COLOR, width=2.5, z=5)
    _line(ax, (1250, rack_y), (front[0] + 20, front[1] + 20), color=PART_COLOR, width=1.8, z=5)
    _box(ax, 1090, rack_y + 5, 200, 170)
    # ダイナモライト（キャリアの下）
    ax.add_patch(Rectangle((1265, rack_y - 55), 50, 40, facecolor="#f2c94c", edgecolor=PART_COLOR, zorder=6))
    # ハブダイナモ
    ax.add_patch(Circle(front, 40, facecolor="#9a9a9a", edgecolor=PART_COLOR, linewidth=1.5, zorder=4))
    # サドルバッグ
    _box(ax, 40, 770, 190, 190)
    # カンチブレーキ（前後）
    ax.add_patch(Rectangle((front[0] - 10, front[1] + 310), 26, 50, facecolor=ACCENT_COLOR, zorder=5))
    ax.add_patch(Rectangle((rear[0] + 70, rear[1] + 300), 26, 50, facecolor=ACCENT_COLOR, zorder=5))
    # 変速レバー（ダウンチューブに付くダブルレバー）
    lever_pos = (bb[0] + (geo.head_bottom[0] - bb[0]) * 0.7, bb[1] + (geo.head_bottom[1] - bb[1]) * 0.7)
    ax.add_patch(Rectangle((lever_pos[0] - 12, lever_pos[1] + 5), 22, 50, facecolor=ACCENT_COLOR, zorder=6,
                           angle=-30))

    labels: list[tuple[Point, Point, str, str]] = [
        ((1190, rack_y + 120), (1450, 1150), "フロントバッグ", "left"),
        ((1280, rack_y), (1450, 980), "フロントキャリア", "left"),
        ((stem_end[0] + 95, stem_end[1] - 60), (1450, 1060), "ランドナーバー", "left"),
        ((1290, rack_y - 35), (1450, 820), "ライト", "left"),
        ((front[0] + 330, front[1] + 150), (1450, 560), "泥よけ（フェンダー）", "left"),
        ((front[0] + 30, front[1] - 20), (1450, 300), "ハブダイナモ（発電機）", "left"),
        ((front[0] + 300, front[1] - 120), (1450, 140), "650B の太めのタイヤ", "left"),
        ((geo.head_top[0], geo.head_top[1]), (800, 1190), "ラグ（管の継ぎ手）", "center"),
        ((front[0] + 3, front[1] + 335), (1450, 690), "カンチブレーキ", "left"),
        ((600, 890), (380, 1190), "クロモリのフレーム", "center"),
        ((lever_pos[0], lever_pos[1] + 30), (-420, 50), "変速レバー（ダブルレバー）", "right"),
        ((geo.saddle_center[0] - 60, geo.saddle_center[1]), (-420, 1150), "革サドル", "right"),
        ((90, 860), (-420, 980), "サドルバッグ", "right"),
        ((rear[0] - 250, rear[1] + 230), (-420, 720), "後ろの泥よけ（輪行時に分割できるものもある）", "right"),
        ((rear[0] - geo.sprocket_radius, rear[1]), (-420, 440), "ワイドレシオのスプロケット", "right"),
        ((bb[0] - 60, bb[1] - 40), (-420, 240), "3 枚または 2 枚のチェーンリング", "right"),
    ]
    for target, text_pos, text, ha in labels:
        _label(ax, target, text_pos, text, ha)
    _finish_bike_axes(ax, "模式図であり、部品の形や付け方は車体によって異なる")
    _save(fig, path)


def make_trail(path: Path) -> None:
    """ヘッド角、フォークオフセット、トレールの関係を示す模式図を描く。"""
    fig, ax = _new_figure(8.5, 6.2)
    radius = 334.0
    head_angle = math.radians(72.0)
    offset = 60.0
    axle = (0.0, radius)
    # 操舵軸の向き（上方向の単位ベクトル）と、前向きの法線
    up = (-math.cos(head_angle), math.sin(head_angle))
    normal = (math.sin(head_angle), math.cos(head_angle))
    base = (axle[0] - offset * normal[0], axle[1] - offset * normal[1])
    t_ground = -base[1] / up[1]
    ground_point = (base[0] + t_ground * up[0], 0.0)
    trail = (radius * math.cos(head_angle) - offset) / math.sin(head_angle)

    ax.plot([-520, 520], [0, 0], color=PART_COLOR, linewidth=1.5, zorder=1)
    ax.add_patch(Circle(axle, radius, fill=False, edgecolor=PART_COLOR, linewidth=7, zorder=2))
    ax.add_patch(Circle(axle, 18, facecolor="#9a9a9a", edgecolor=PART_COLOR, zorder=4))
    # 操舵軸（破線）とヘッドチューブ
    far = 900.0
    ax.plot([ground_point[0], base[0] + far * up[0]], [0, base[1] + far * up[1]], color=TEXT_SECONDARY,
            linestyle="--", linewidth=1.2, zorder=3)
    head_lo = (base[0] + 520 * up[0], base[1] + 520 * up[1])
    head_hi = (base[0] + 680 * up[0], base[1] + 680 * up[1])
    _line(ax, head_lo, head_hi, width=12, z=4)
    # フォーク（操舵軸に沿って下り、先端で前に曲がる）
    bend = (base[0] + 130 * up[0], base[1] + 130 * up[1])
    _line(ax, head_lo, bend, color=PART_COLOR, width=5, z=4)
    _line(ax, bend, axle, color=PART_COLOR, width=5, z=4)
    # オフセット（車軸から操舵軸への垂線）
    ax.plot([axle[0], base[0]], [axle[1], base[1]], color=ACCENT_COLOR, linewidth=2.5, zorder=5)
    ax.text(axle[0] + 40, axle[1] - 70, f"フォークオフセット\n（この例では {offset:.0f} mm）", fontsize=10,
            color=ACCENT_COLOR, ha="left", va="center")
    # ヘッド角
    ax.add_patch(Arc(ground_point, 260, 260, theta1=180 - math.degrees(head_angle), theta2=180,
                     color=TEXT_SECONDARY, linewidth=1.2))
    _label(ax, (ground_point[0] - 125, 40), (-420, 160), "ヘッド角（この例では 72°）", ha="center", size=9)
    ax.text(base[0] + 760 * up[0] + 30, base[1] + 760 * up[1], "操舵軸（ハンドルを切る軸）", ha="left",
            fontsize=10, color=TEXT_SECONDARY)
    ax.text(head_hi[0] + 110, (head_lo[1] + head_hi[1]) / 2, "ヘッドチューブ", ha="left", fontsize=10,
            color=FRAME_COLOR)
    ax.add_patch(Rectangle((-80, -50), 220, 110, fill=False, edgecolor=FRAME_COLOR, linewidth=1.2, zorder=6))
    ax.text(0, -110, "← 後ろ　　　　前 →", ha="center", fontsize=9, color=TEXT_SECONDARY)
    ax.set_xlim(-620, 1050)
    ax.set_ylim(-160, 1000)
    ax.set_aspect("equal")
    ax.axis("off")

    # 接地点の付近を拡大した図
    inset = ax.inset_axes((0.62, 0.02, 0.37, 0.36))
    inset.add_patch(Circle(axle, radius, fill=False, edgecolor=PART_COLOR, linewidth=4, zorder=2))
    inset.plot([-80, 140], [0, 0], color=PART_COLOR, linewidth=1.2)
    inset.plot([ground_point[0], ground_point[0] + 90 * up[0] / up[1]], [0, 90], color=TEXT_SECONDARY,
               linestyle="--", linewidth=1.2)
    inset.add_patch(Circle((0, 0), 3.5, facecolor=TEXT_PRIMARY, zorder=6))
    inset.add_patch(Circle(ground_point, 3.5, facecolor=TEXT_SECONDARY, zorder=6))
    inset.annotate("", xy=(0, -12), xytext=(ground_point[0], -12),
                   arrowprops={"arrowstyle": "<->", "color": FRAME_COLOR, "linewidth": 1.8})
    inset.text(ground_point[0] / 2, -24, f"トレール（約 {trail:.0f} mm）", ha="center", va="top", fontsize=9,
               color=FRAME_COLOR)
    inset.text(-5, 12, "タイヤの\n接地点", ha="right", fontsize=8, color=TEXT_PRIMARY)
    inset.text(ground_point[0] + 6, 12, "操舵軸と\n地面の交点", ha="left", fontsize=8, color=TEXT_SECONDARY)
    inset.set_xlim(-80, 140)
    inset.set_ylim(-50, 60)
    inset.set_aspect("equal")
    inset.set_xticks([])
    inset.set_yticks([])
    for spine in inset.spines.values():
        spine.set_color(FRAME_COLOR)
    inset.set_title("接地点の付近の拡大", fontsize=9, color=FRAME_COLOR)
    _save(fig, path)


def make_gear_chart(path: Path) -> None:
    """3 枚のチェーンリングとスプロケットの組み合わせごとの展開（1 回転で進む距離）を描く。"""
    circumference = math.pi * (584 + 2 * 42) / 1000  # 650B×42 のタイヤの周長（m）
    sprockets = [12, 14, 16, 18, 21, 24, 28, 32]
    chainrings = [48, 36, 26]
    fig, ax = _new_figure(8.5, 5.0)
    for color, ring in zip(SERIES_COLORS, chainrings):
        values = [ring / s * circumference for s in sprockets]
        ax.plot(sprockets, values, marker="o", color=color, linewidth=2, label=f"チェーンリング {ring} 枚歯")
        ax.text(sprockets[-1] + 0.4, values[-1], f"{values[-1]:.1f} m", va="center", fontsize=9, color=color)
        ax.text(sprockets[0] - 0.4, values[0], f"{values[0]:.1f} m", va="center", ha="right", fontsize=9,
                color=color)
    ax.set_xticks(sprockets)
    ax.set_xlim(10, 34.5)
    ax.set_ylim(0, 9.5)
    ax.set_xlabel("スプロケットの歯数")
    ax.set_ylabel("ペダル 1 回転で進む距離（m）")
    ax.grid(True, color=GRID_COLOR, linewidth=0.8)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.legend(frameon=False, loc="upper right")
    ax.set_title("650B×42 のタイヤ（周長は約 2.1 m）の場合", fontsize=10, color=TEXT_SECONDARY)
    _save(fig, path)


def make_bike_family(path: Path) -> None:
    """旅の自転車の位置付けを 2 つの軸で示す図を描く。"""
    fig, ax = _new_figure(8.5, 6.0)
    for bike in BIKE_TYPES:
        color = ACCENT_COLOR if bike.is_main else FRAME_COLOR
        size = 260 if bike.is_main else 120
        ax.scatter([bike.speed], [bike.load], s=size, color=color, zorder=3)
        weight = "bold" if bike.is_main else "normal"
        ax.text(bike.speed + bike.dx, bike.load + bike.dy, bike.name, ha="center", va="center", fontsize=11,
                fontweight=weight, color=TEXT_PRIMARY, zorder=4)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 10.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("舗装路での軽快さ →")
    ax.set_ylabel("積める荷物の量・装備の充実 →")
    ax.grid(False)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color(TEXT_SECONDARY)
    ax.spines["bottom"].set_color(TEXT_SECONDARY)
    ax.text(10.4, 0.25, "製品によって性格は大きく異なるため、おおまかな目安である", ha="right", fontsize=8,
            color=TEXT_SECONDARY)
    _save(fig, path)


def make_timeline(path: Path) -> None:
    """ランドナーの歴史の年表を描く。上がフランス、下が日本の出来事。"""
    fig, ax = _new_figure(11, 5.2)
    start, end = 1880, 2030
    ax.plot([start, end], [0, 0], color=PART_COLOR, linewidth=2, zorder=1)
    for year in range(1880, 2031, 20):
        ax.plot([year, year], [-0.12, 0.12], color=PART_COLOR, linewidth=1, zorder=1)
        ax.text(year, -0.35 if year % 40 == 0 else 0.3, str(year), ha="center", va="center", fontsize=8,
                color=TEXT_SECONDARY)
    for event in EVENTS:
        color = JAPAN_COLOR if event.is_japan else FRANCE_COLOR
        sign = -1 if event.is_japan else 1
        y = sign * event.height
        ax.plot([event.year, event.label_x], [0, y], color=color, linewidth=1, zorder=2)
        ax.scatter([event.year], [0], s=36, color=color, zorder=3)
        ax.text(event.label_x, y, event.label, ha="center", va="center", fontsize=8.5, color=TEXT_PRIMARY, zorder=4,
                bbox={"boxstyle": "round,pad=0.3", "facecolor": SURFACE_COLOR, "edgecolor": color})
    ax.text(start - 2, 3.4, "フランス", fontsize=11, color=FRANCE_COLOR, fontweight="bold", ha="left")
    ax.text(start - 2, -3.9, "日本", fontsize=11, color=JAPAN_COLOR, fontweight="bold", ha="left")
    ax.set_xlim(start - 5, end + 25)
    ax.set_ylim(-4.2, 4.0)
    ax.axis("off")
    _save(fig, path)


def make_loading(path: Path) -> None:
    """荷物を積む位置の候補を示す模式図を描く。"""
    geo = BikeGeometry()
    fig, ax = _new_figure(11, 5.6)
    _draw_wheel(ax, geo.rear_axle, geo)
    _draw_wheel(ax, geo.front_axle, geo)
    _draw_frame(ax, geo)
    _draw_drivetrain(ax, geo)
    _draw_randonneur_bar(ax, geo)
    front = geo.front_axle
    # フロントバッグ
    _line(ax, (1000, 820), (1290, 820), color=PART_COLOR, width=2.5, z=5)
    _box(ax, 1090, 825, 200, 170, highlight=True)
    # 前輪のサイドバッグ（ローライダー）
    _line(ax, (front[0] - 40, front[1] + 150), (front[0] + 40, front[1] + 150), color=PART_COLOR, width=2.5, z=5)
    _box(ax, front[0] - 110, front[1] - 60, 200, 230)
    # サドルバッグ
    _box(ax, 40, 770, 190, 190, highlight=True)
    # 後輪のサイドバッグ（パニアバッグ）
    _line(ax, (-120, 720), (280, 720), color=PART_COLOR, width=2.5, z=5)
    _box(ax, -150, 400, 300, 310)
    # フレームバッグ
    tri = Polygon([(320, 850), (860, 865), (720, 610), (380, 640)], closed=True, facecolor=BAG_FILL,
                  edgecolor=BAG_COLOR,
                  linewidth=1.5, zorder=6, alpha=0.9)
    ax.add_patch(tri)
    # 重心の目安
    ax.add_patch(Circle((560, 560), 26, facecolor=SURFACE_COLOR, edgecolor=TEXT_PRIMARY, linewidth=2, zorder=7))
    ax.plot([534, 586], [560, 560], color=TEXT_PRIMARY, linewidth=1.5, zorder=8)
    ax.plot([560, 560], [534, 586], color=TEXT_PRIMARY, linewidth=1.5, zorder=8)

    labels: list[tuple[Point, Point, str, str]] = [
        ((1190, 960), (1450, 1150), "フロントバッグ：走りながら出し入れしやすい\n（ランドナーの伝統的な積み方）", "left"),
        ((front[0] + 80, front[1] + 60), (1450, 700), "前輪のサイドバッグ：低い位置に積める\n（キャンピング車で使う）", "left"),
        ((560, 560), (1450, 330), "人と車体を合わせた重心の目安：\n荷物は重心の近く・低い位置に", "left"),
        ((130, 940), (-420, 1150), "サドルバッグ：雨具や工具など\n（ランドナーの伝統的な積み方）", "right"),
        ((600, 800), (-420, 930), "フレームバッグ：重い物を\n中央に積める", "right"),
        ((-140, 520), (-420, 560), "後輪のサイドバッグ\n（パニアバッグ）：\n容量が大きい", "right"),
    ]
    for target, text_pos, text, ha in labels:
        _label(ax, target, text_pos, text, ha, size=9.5)
    _finish_bike_axes(ax, "赤い枠は、ランドナーで伝統的に使われてきた積み方を示す")
    ax.set_xlim(-1000, 2060)
    _save(fig, path)


def generate_all(out_dir: Path) -> None:
    """すべての図を生成する。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    _setup_matplotlib()
    make_bike_family(out_dir / "bike_family.png")
    make_timeline(out_dir / "timeline.png")
    make_randonneur_parts(out_dir / "randonneur_parts.png")
    make_trail(out_dir / "trail.png")
    make_gear_chart(out_dir / "gear_chart.png")
    make_loading(out_dir / "loading.png")


if __name__ == "__main__":
    generate_all(Path(__file__).resolve().parent.parent / "_generated")
