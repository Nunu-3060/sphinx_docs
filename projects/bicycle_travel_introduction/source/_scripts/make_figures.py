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
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.axes import Axes  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import Arc, Circle, Polygon, Rectangle  # noqa: E402

# 色（白い背景の上で読みやすい値）
SERIES_COLORS = ["#2a78d6", "#c2410c", "#15803d"]
ACCENT_COLOR = "#c2410c"
GOOD_COLOR = "#15803d"
TEXT_PRIMARY = "#0b0b0b"
TEXT_SECONDARY = "#52514e"
GRID_COLOR = "#e4e3df"
SURFACE_COLOR = "#ffffff"
FRAME_COLOR = "#2a78d6"
PART_COLOR = "#3f3f3f"
BAG_COLOR = "#7a9cc6"
BAG_EDGE = "#4a6c96"
BAG2_COLOR = "#c9a46a"
BAG2_EDGE = "#8a6a3a"
GROUND_COLOR = "#e9e7e1"

# 日本語を表示できるフォント（Windows 標準のフォントを優先順に並べる）
FONT_CANDIDATES = [
    Path("C:/Windows/Fonts/YuGothM.ttc"),
    Path("C:/Windows/Fonts/meiryo.ttc"),
    Path("C:/Windows/Fonts/msgothic.ttc"),
]

DPI = 150

Point = tuple[float, float]


@dataclass(frozen=True)
class BikeGeometry:
    """自転車の模式図の各点の座標（単位は mm、右が前）。"""

    rear_axle: Point = (0.0, 340.0)
    front_axle: Point = (1030.0, 340.0)
    bottom_bracket: Point = (430.0, 270.0)
    seat_cluster: Point = (262.0, 790.0)
    head_top: Point = (930.0, 770.0)
    head_bottom: Point = (962.0, 625.0)
    saddle_center: Point = (232.0, 905.0)
    wheel_radius: float = 340.0
    rim_radius: float = 305.0
    chainring_radius: float = 100.0
    sprocket_radius: float = 50.0
    crank_length: float = 170.0


@dataclass(frozen=True)
class Load:
    """積載の模式図に描く荷物。"""

    x: float
    y: float
    width: float
    height: float
    mass: float
    color: str
    edge: str


@dataclass(frozen=True)
class City:
    """日没時刻の図に載せる都市。"""

    name: str
    latitude: float
    longitude: float


CITIES: list[City] = [
    City("札幌", 43.06, 141.35),
    City("東京", 35.69, 139.69),
    City("那覇", 26.21, 127.68),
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


def _style_graph(ax: Axes) -> None:
    """グラフの軸と目盛り線を整える。"""
    ax.grid(True, color=GRID_COLOR, linewidth=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def _line(ax: Axes, p: Point, q: Point, color: str = FRAME_COLOR, width: float = 5.0, z: int = 3) -> None:
    """2 点を結ぶ線を引く。"""
    ax.plot([p[0], q[0]], [p[1], q[1]], color=color, linewidth=width, solid_capstyle="round", zorder=z)


def _label(ax: Axes, target: Point, text_pos: Point, text: str, ha: str = "center", size: float = 10) -> None:
    """引き出し線付きのラベルを付ける。"""
    ax.annotate(text, xy=target, xytext=text_pos, ha=ha, va="center", fontsize=size, color=TEXT_PRIMARY,
                bbox={"boxstyle": "round,pad=0.15", "facecolor": SURFACE_COLOR, "edgecolor": "none", "alpha": 0.85},
                arrowprops={"arrowstyle": "-", "color": TEXT_SECONDARY, "linewidth": 0.8,
                            "shrinkA": 2, "shrinkB": 0}, zorder=8)


def _draw_wheel(ax: Axes, center: Point, geo: BikeGeometry, spokes: bool = True) -> None:
    """タイヤ、リム、スポーク、ハブを描く。"""
    ax.add_patch(Circle(center, geo.wheel_radius, fill=False, edgecolor=PART_COLOR, linewidth=7, zorder=2))
    ax.add_patch(Circle(center, geo.rim_radius, fill=False, edgecolor="#9a9a9a", linewidth=2, zorder=2))
    if spokes:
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


def _draw_flat_bar(ax: Axes, geo: BikeGeometry) -> Point:
    """ステムとフラットハンドルを描き、ハンドルの位置を返す。"""
    stem_end = (geo.head_top[0] + 60, geo.head_top[1] + 50)
    _line(ax, geo.head_top, (geo.head_top[0] - 8, geo.head_top[1] + 40), color=PART_COLOR, width=4)
    _line(ax, (geo.head_top[0] - 8, geo.head_top[1] + 40), stem_end, color=PART_COLOR, width=4)
    ax.add_patch(Circle(stem_end, 16, facecolor=PART_COLOR, zorder=5))
    _line(ax, stem_end, (stem_end[0] - 85, stem_end[1] + 35), color=PART_COLOR, width=3)
    return stem_end


def _draw_rear_rack(ax: Axes, geo: BikeGeometry) -> Point:
    """リアキャリアを描き、荷台の後端の位置を返す。"""
    top_front = (geo.seat_cluster[0] - 20, geo.seat_cluster[1] - 70)
    top_rear = (geo.rear_axle[0] - 150, top_front[1])
    _line(ax, top_front, top_rear, color=PART_COLOR, width=3, z=4)
    _line(ax, top_rear, geo.rear_axle, color=PART_COLOR, width=2, z=4)
    _line(ax, (top_rear[0] + 120, top_rear[1]), geo.rear_axle, color=PART_COLOR, width=2, z=4)
    return top_rear


def _draw_fenders(ax: Axes, geo: BikeGeometry) -> None:
    """前後の泥よけを描く。"""
    for center, start, end in ((geo.rear_axle, 15, 200), (geo.front_axle, -30, 165)):
        ax.add_patch(Arc(center, 2 * geo.wheel_radius + 70, 2 * geo.wheel_radius + 70, theta1=start, theta2=end,
                         edgecolor="#8a8a8a", linewidth=4, zorder=3))


def _finish_bike_axes(ax: Axes, note: str, xlim: tuple[float, float], ylim: tuple[float, float]) -> None:
    """自転車の模式図の軸を整える。"""
    ax.text((xlim[0] + xlim[1]) / 2, ylim[0] + 40, note, ha="center", fontsize=8, color=TEXT_SECONDARY)
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect("equal")
    ax.axis("off")


def make_travel_bike_parts(path: Path) -> None:
    """旅仕様のクロスバイクを例に、旅で知っておきたい各部の名称を示す模式図を描く。"""
    geo = BikeGeometry()
    fig, ax = _new_figure(11, 5.8)
    _draw_wheel(ax, geo.rear_axle, geo)
    _draw_wheel(ax, geo.front_axle, geo)
    _draw_fenders(ax, geo)
    _draw_frame(ax, geo)
    pedal = _draw_drivetrain(ax, geo)
    bar = _draw_flat_bar(ax, geo)
    rack_rear = _draw_rear_rack(ax, geo)
    # ブレーキレバー・変速レバー（ハンドルの上に小さく描く）
    lever = (bar[0] - 70, bar[1] + 28)
    ax.add_patch(Rectangle((lever[0] - 14, lever[1] - 6), 40, 14, facecolor=ACCENT_COLOR, zorder=6))
    # 前後のブレーキ
    front_brake = (geo.front_axle[0] - 20, geo.front_axle[1] + geo.wheel_radius + 22)
    ax.add_patch(Rectangle((front_brake[0] - 18, front_brake[1] - 30), 36, 40, facecolor=ACCENT_COLOR, zorder=5))
    # リアディレイラー
    derailleur = (geo.rear_axle[0] + 10, geo.rear_axle[1] - 95)
    ax.add_patch(Rectangle((derailleur[0] - 20, derailleur[1] - 30), 40, 60, facecolor=ACCENT_COLOR, zorder=5))
    # ライト
    light = (bar[0] + 35, bar[1] - 40)
    ax.add_patch(Rectangle(light, 70, 40, facecolor="#f5d76e", edgecolor=PART_COLOR, linewidth=1, zorder=6))
    # ボトルとボトルケージ
    ax.add_patch(Rectangle((600, 420), 60, 170, angle=-25, facecolor="#9fd3c7", edgecolor=PART_COLOR, zorder=5))
    # クイックリリース（前輪のハブのレバー）
    _line(ax, geo.front_axle, (geo.front_axle[0] + 70, geo.front_axle[1] - 25), color=ACCENT_COLOR, width=4, z=6)

    bb = geo.bottom_bracket
    rear = geo.rear_axle
    front = geo.front_axle
    labels: list[tuple[Point, Point, str, str]] = [
        ((geo.saddle_center[0] - 80, geo.saddle_center[1]), (-420, 1050), "サドル", "right"),
        ((250, 845), (-420, 930), "シートポスト", "right"),
        (((rack_rear[0] + geo.seat_cluster[0]) / 2, rack_rear[1]), (-420, 810), "リアキャリア", "right"),
        ((rear[0] - 380, rear[1] + 160), (-420, 650), "泥よけ", "right"),
        ((rear[0] - geo.sprocket_radius, rear[1] + 10), (-420, 520), "スプロケット", "right"),
        ((140, 330), (-420, 400), "チェーン", "right"),
        ((derailleur[0] - 20, derailleur[1] - 10), (-420, 250), "リアディレイラー（変速機）", "right"),
        ((rear[0] + geo.wheel_radius * math.cos(math.radians(-130)),
          rear[1] + geo.wheel_radius * math.sin(math.radians(-130))), (-420, 100), "タイヤ", "right"),
        (((geo.seat_cluster[0] + geo.head_top[0]) / 2, (geo.seat_cluster[1] + geo.head_top[1]) / 2 + 5),
         (560, 1060), "フレーム", "center"),
        ((lever[0], lever[1] + 8), (1460, 1120), "ブレーキレバー・変速レバー", "left"),
        ((bar[0], bar[1]), (1460, 1000), "ハンドル・ステム", "left"),
        ((light[0] + 70, light[1] + 20), (1460, 880), "ライト", "left"),
        ((front_brake[0] + 18, front_brake[1]), (1460, 760), "ブレーキ", "left"),
        ((990, 500), (1460, 640), "フロントフォーク", "left"),
        ((front[0] + 70, front[1] - 25), (1460, 470), "クイックリリース（車輪の固定）", "left"),
        ((front[0] + 160 * math.cos(math.radians(60)), front[1] + 160 * math.sin(math.radians(60))),
         (1460, 330), "スポーク", "left"),
        ((front[0] + geo.rim_radius * math.cos(math.radians(-35)),
          front[1] + geo.rim_radius * math.sin(math.radians(-35))), (1460, 190), "リム", "left"),
        ((640, 540), (760, 660), "ボトルケージ", "center"),
        ((bb[0] + geo.chainring_radius * math.cos(math.radians(-110)),
          bb[1] + geo.chainring_radius * math.sin(math.radians(-110))), (520, -110), "チェーンリング", "center"),
        ((pedal[0] + 30, pedal[1]), (820, 20), "ペダル", "left"),
        (((bb[0] + pedal[0]) / 2 - 5, (bb[1] + pedal[1]) / 2), (300, 0), "クランク", "right"),
    ]
    for target, text_pos, text, ha in labels:
        _label(ax, target, text_pos, text, ha)
    _finish_bike_axes(ax, "旅仕様のクロスバイクを例にした模式図。部品の形や比率は実際とは異なる。",
                      (-900, 1950), (-240, 1180))
    _save(fig, path)


def make_gear_development(path: Path) -> None:
    """ギアの組み合わせごとに、ペダル 1 回転で進む距離をグラフにする。"""
    circumference = 2.15  # 700×32C 程度のタイヤの外周（m）
    cogs = np.array([11, 13, 15, 17, 19, 21, 24, 28, 32, 36])
    chainrings = [(50, "前 50 T（ロードバイクの大きいギア）"), (34, "前 34 T（ロードバイクの小さいギア）"),
                  (30, "前 30 T（旅向けの軽いギア）")]
    fig, ax = _new_figure(9, 5)
    for (teeth, name), color in zip(chainrings, SERIES_COLORS):
        development = teeth / cogs * circumference
        ax.plot(cogs, development, marker="o", color=color, linewidth=2, label=name)
    ax.axhspan(0, 2.2, color="#e9f5ec", zorder=0)
    ax.text(35.6, 1.1, "荷物を積んで坂を\n登りやすい範囲（目安）", ha="right", va="center", fontsize=9, color=GOOD_COLOR)
    ax.set_xlabel("後ろのギア（スプロケット）の歯数 T")
    ax.set_ylabel("ペダル 1 回転で進む距離（m）")
    ax.set_xticks(list(cogs))
    ax.set_ylim(0, 10.5)
    _style_graph(ax)
    ax.legend(frameon=False, fontsize=9, loc="upper right")
    fig.text(0.5, 0.01, "タイヤの外周を 2.15 m（700×32C 程度）として計算した。", ha="center", fontsize=8,
             color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def _draw_simple_bike(ax: Axes, geo: BikeGeometry) -> None:
    """積載の模式図用に、部品を省いた自転車を描く。"""
    _draw_wheel(ax, geo.rear_axle, geo, spokes=False)
    _draw_wheel(ax, geo.front_axle, geo, spokes=False)
    _draw_frame(ax, geo)
    _draw_flat_bar(ax, geo)
    ax.add_patch(Circle(geo.bottom_bracket, geo.chainring_radius, fill=False, edgecolor=PART_COLOR, linewidth=2,
                        zorder=4))


def _draw_loads(ax: Axes, loads: list[Load]) -> Point:
    """荷物を描き、荷物全体の重心の位置を返す。"""
    total = 0.0
    sx = 0.0
    sy = 0.0
    for load in loads:
        ax.add_patch(Rectangle((load.x, load.y), load.width, load.height, facecolor=load.color, edgecolor=load.edge,
                               linewidth=1.5, zorder=6, alpha=0.95))
        ax.text(load.x + load.width / 2, load.y + load.height / 2, f"{load.mass:g} kg", ha="center", va="center",
                fontsize=8, color=TEXT_PRIMARY, zorder=7)
        total += load.mass
        sx += load.mass * (load.x + load.width / 2)
        sy += load.mass * (load.y + load.height / 2)
    return (sx / total, sy / total)


def make_loading_layout(path: Path) -> None:
    """キャリアとパニアバッグ、バイクパッキングの積み方と荷物の重心を比べる模式図を描く。"""
    geo = BikeGeometry()
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    layouts: list[tuple[str, list[Load], str]] = [
        ("キャリア＋パニアバッグ",
         [Load(-200, 330, 260, 320, 6, BAG_COLOR, BAG_EDGE),
          Load(-150, 725, 320, 110, 3, BAG2_COLOR, BAG2_EDGE),
          Load(960, 830, 170, 130, 1.5, BAG2_COLOR, BAG2_EDGE)],
         "荷物が低い位置にまとまり、重心が低い。\n積める量が多い。後ろが重くなりすぎないよう配分する。"),
        ("バイクパッキング",
         [Load(-180, 790, 320, 130, 3, BAG_COLOR, BAG_EDGE),
          Load(350, 520, 480, 200, 3, BAG2_COLOR, BAG2_EDGE),
          Load(1000, 720, 160, 150, 2.5, BAG_COLOR, BAG_EDGE)],
         "キャリアが要らず軽い。悪路や輪行に向く。\n荷物の位置が高く、積める量は少ない。"),
    ]
    for ax, (title, loads, note) in zip(axes, layouts):
        ax.set_facecolor(SURFACE_COLOR)
        _draw_simple_bike(ax, geo)
        if title.startswith("キャリア"):
            _draw_rear_rack(ax, geo)
        cog = _draw_loads(ax, loads)
        ax.plot([cog[0]], [cog[1]], marker="X", markersize=13, color=ACCENT_COLOR, markeredgecolor=SURFACE_COLOR,
                zorder=9)
        ax.annotate("荷物の重心", xy=cog, xytext=(cog[0] + 40, 1180), ha="center", fontsize=9, color=ACCENT_COLOR,
                    arrowprops={"arrowstyle": "-", "color": ACCENT_COLOR, "linewidth": 0.8}, zorder=9)
        ax.axhline(cog[1], color=ACCENT_COLOR, linewidth=0.8, linestyle="--", zorder=1)
        ax.text(-440, cog[1] + 20, f"約 {cog[1] / 10:.0f} cm", ha="left", fontsize=8, color=ACCENT_COLOR)
        ax.add_patch(Rectangle((-450, -40), 1900, 40, facecolor=GROUND_COLOR, edgecolor="none", zorder=0))
        ax.set_title(title, fontsize=12)
        ax.text(500, -110, note, ha="center", va="top", fontsize=9, color=TEXT_PRIMARY)
        ax.set_xlim(-450, 1450)
        ax.set_ylim(-420, 1300)
        ax.set_aspect("equal")
        ax.axis("off")
    fig.text(0.5, 0.01, "荷物の重さと位置は一例の模式図。重心の高さは図の上での値で、目安を示すにとどまる。",
             ha="center", fontsize=8, color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_daily_distance(path: Path) -> None:
    """行動時間と走行中の平均速度から、1 日に走れる距離の目安をグラフにする。"""
    hours = np.linspace(3, 10, 71)
    rest_ratio = 0.25
    speeds = [(15, "走行中の平均 15 km/h（荷物が多い・坂が多い）"), (18, "走行中の平均 18 km/h（標準）"),
              (21, "走行中の平均 21 km/h（身軽・平坦）")]
    fig, ax = _new_figure(9, 5)
    for (speed, name), color in zip(speeds, SERIES_COLORS):
        ax.plot(hours, speed * hours * (1 - rest_ratio), color=color, linewidth=2, label=name)
    for low, high, text in ((30, 50, "初心者の日帰り"), (60, 100, "宿泊を伴う旅の 1 日")):
        ax.axhspan(low, high, color="#f3f1ea", zorder=0)
        ax.text(9.9, (low + high) / 2, text, ha="right", va="center", fontsize=9, color=TEXT_SECONDARY)
    ax.set_xlabel("行動時間（出発から到着まで、休憩を含む）［時間］")
    ax.set_ylabel("走行距離（km）")
    ax.set_xlim(3, 10)
    ax.set_ylim(0, 170)
    _style_graph(ax)
    ax.legend(frameon=False, fontsize=9, loc="upper left", bbox_to_anchor=(0.0, 0.99))
    fig.text(0.5, 0.01, "行動時間の 4 分の 1 を休憩（食事、観光、信号待ちを含む）とした場合の計算値。",
             ha="center", fontsize=8, color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def make_climb_time(path: Path) -> None:
    """獲得標高が増えると走行時間がどのくらい延びるかをグラフにする。"""
    distance = 60.0
    flat_speed = 18.0
    gains = np.linspace(0, 2000, 81)
    rates = [(800, "身軽な場合（1 時間に 800 m 登る）"), (500, "荷物を積んだ場合（1 時間に 500 m 登る）")]
    fig, ax = _new_figure(9, 5)
    for (rate, name), color in zip(rates, SERIES_COLORS):
        ax.plot(gains, distance / flat_speed + gains / rate, color=color, linewidth=2, label=name)
    ax.axhline(distance / flat_speed, color=TEXT_SECONDARY, linewidth=1, linestyle="--")
    ax.text(1990, distance / flat_speed - 0.25, "平坦な道だけの場合（約 3.3 時間）", ha="right", fontsize=9,
            color=TEXT_SECONDARY)
    ax.set_xlabel("獲得標高（m）")
    ax.set_ylabel("走行時間（休憩を除く）［時間］")
    ax.set_xlim(0, 2000)
    ax.set_ylim(0, 8.5)
    _style_graph(ax)
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    fig.text(0.5, 0.01, "距離 60 km、平坦な道での平均速度 18 km/h として、登りの分の時間を加えた目安。",
             ha="center", fontsize=8, color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def _sunset_hour(latitude: float, longitude: float, day_of_year: np.ndarray) -> np.ndarray:
    """日本標準時での日没時刻（時）を、米国海洋大気庁（NOAA）の近似式で計算する。"""
    gamma = 2 * np.pi / 365 * (day_of_year - 1)
    eqtime = 229.18 * (0.000075 + 0.001868 * np.cos(gamma) - 0.032077 * np.sin(gamma)
                       - 0.014615 * np.cos(2 * gamma) - 0.040849 * np.sin(2 * gamma))
    decl = (0.006918 - 0.399912 * np.cos(gamma) + 0.070257 * np.sin(gamma) - 0.006758 * np.cos(2 * gamma)
            + 0.000907 * np.sin(2 * gamma) - 0.002697 * np.cos(3 * gamma) + 0.00148 * np.sin(3 * gamma))
    lat = math.radians(latitude)
    cos_ha = np.cos(np.radians(90.833)) / (math.cos(lat) * np.cos(decl)) - math.tan(lat) * np.tan(decl)
    ha = np.degrees(np.arccos(np.clip(cos_ha, -1.0, 1.0)))
    minutes_utc = 720 - 4 * (longitude - ha) - eqtime
    result: np.ndarray = (minutes_utc / 60 + 9) % 24
    return result


def make_sunset_times(path: Path) -> None:
    """札幌、東京、那覇の日没時刻の年間の変化をグラフにする。"""
    days = np.arange(1, 366)
    fig, ax = _new_figure(9, 5)
    for city, color in zip(CITIES, SERIES_COLORS):
        ax.plot(days, _sunset_hour(city.latitude, city.longitude, days), color=color, linewidth=2, label=city.name)
    month_starts = [1, 32, 60, 91, 121, 152, 182, 213, 244, 274, 305, 335]
    ax.set_xticks([d + 14 for d in month_starts])
    ax.set_xticklabels([f"{m} 月" for m in range(1, 13)])
    ticks = [16.0, 16.5, 17.0, 17.5, 18.0, 18.5, 19.0, 19.5, 20.0]
    ax.set_yticks(ticks)
    ax.set_yticklabels([f"{int(t)}:{int(round((t % 1) * 60)):02d}" for t in ticks])
    ax.set_ylim(16, 20)
    ax.set_xlim(1, 365)
    ax.set_ylabel("日没時刻（日本標準時）")
    _style_graph(ax)
    ax.legend(frameon=False, fontsize=10, loc="upper left")
    fig.text(0.5, 0.01, "天文計算による近似値（誤差は数分程度）。正確な時刻は国立天文台の暦計算室で確認できる。",
             ha="center", fontsize=8, color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def _profile(distance: np.ndarray, hills: list[tuple[float, float, float]], base: float) -> np.ndarray:
    """山（中心の距離、高さ、幅）を重ねて、模式的な標高の断面を作る。"""
    elevation = np.full_like(distance, base)
    for center, height, width in hills:
        elevation += height * np.exp(-((distance - center) / width) ** 2)
    return elevation


def make_model_profile(path: Path) -> None:
    """1 泊 2 日のモデルプランの行程を、距離と標高の模式図で示す。"""
    fig, axes = plt.subplots(2, 1, figsize=(10, 6), dpi=DPI)
    fig.patch.set_facecolor(SURFACE_COLOR)
    days: list[tuple[str, float, list[tuple[float, float, float]], float,
                     list[tuple[float, str]], list[tuple[float, str]]]] = [
        ("1 日目：駅 A まで輪行し、海沿いを走って峠を越える（約 70 km）", 70,
         [(48, 520, 9.0), (20, 40, 6.0)], 10,
         [(0, "駅 A\n（組み立て）"), (25, "道の駅で昼食"), (48, "峠"), (70, "宿")],
         [(30, "駅 B"), (62, "駅 C")]),
        ("2 日目：川沿いを下り、自宅まで自走する（約 60 km）", 60,
         [(8, 120, 6.0)], 40,
         [(0, "宿"), (22, "補給"), (40, "観光地"), (60, "自宅")],
         [(15, "駅 D"), (45, "駅 E")]),
    ]
    for ax, (title, length, hills, base, points, stations) in zip(axes, days):
        ax.set_facecolor(SURFACE_COLOR)
        distance = np.linspace(0, length, 300)
        elevation = _profile(distance, hills, base)
        if length == 60:
            elevation = elevation - distance * 0.5
        ax.fill_between(distance, 0, elevation, color="#dbe7f6", zorder=1)
        ax.plot(distance, elevation, color=SERIES_COLORS[0], linewidth=2, zorder=2)
        for x, name in points:
            y = float(np.interp(x, distance, elevation))
            ax.plot([x], [y], marker="o", color=PART_COLOR, zorder=3)
            ax.text(x, y + 45, name, ha="center", va="bottom", fontsize=8, color=TEXT_PRIMARY, zorder=4)
        for x, name in stations:
            ax.plot([x], [0], marker="^", markersize=9, color=GOOD_COLOR, zorder=3, clip_on=False)
            ax.text(x + 0.9, 8, name, ha="left", va="bottom", fontsize=8, color=GOOD_COLOR, zorder=4)
        ax.set_title(title, fontsize=11, loc="left")
        ax.set_xlim(0, 72)
        ax.set_ylim(0, 720)
        ax.set_ylabel("標高（m）")
        _style_graph(ax)
    axes[1].set_xlabel("出発地からの距離（km）")
    axes[0].plot([], [], marker="^", linestyle="none", color=GOOD_COLOR, label="途中で輪行して帰れる駅（逃げ道）")
    axes[0].legend(frameon=False, fontsize=8, loc="upper left")
    fig.text(0.5, 0.01, "架空の行程を模式的に示した図。地名や標高は実在の場所を表すものではない。",
             ha="center", fontsize=8, color=TEXT_SECONDARY)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, facecolor=SURFACE_COLOR)
    plt.close(fig)


def generate_all(out_dir: Path) -> None:
    """すべての図を out_dir に出力する。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    _setup_matplotlib()
    make_travel_bike_parts(out_dir / "travel_bike_parts.png")
    make_gear_development(out_dir / "gear_development.png")
    make_loading_layout(out_dir / "loading_layout.png")
    make_daily_distance(out_dir / "daily_distance.png")
    make_climb_time(out_dir / "climb_time.png")
    make_sunset_times(out_dir / "sunset_times.png")
    make_model_profile(out_dir / "model_profile.png")


if __name__ == "__main__":
    generate_all(Path(__file__).resolve().parent.parent / "_generated")
