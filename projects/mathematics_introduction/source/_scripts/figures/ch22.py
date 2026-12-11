"""第 22 章 数学の歴史の図."""

from collections.abc import Callable, Sequence

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from figures import common  # noqa: F401

Event = tuple[float, str, str]
Era = tuple[float, float, str]

ANCIENT_EVENTS: list[Event] = [
    (-1800, '前 1800 ごろ', 'プリンプトン 322'),
    (-1600, '前 1600 前後', 'リンド・パピルス'),
    (-300, '前 300 ごろ', 'エウクレイデス『原論』'),
    (-250, '前 3 世紀', 'アルキメデス'),
    (50, '1 世紀ごろ', '『九章算術』'),
    (628, '628', 'ブラーマグプタ：ゼロの計算'),
    (830, '9 世紀前半', 'フワーリズミーの代数学'),
    (1202, '1202', 'フィボナッチ『算盤の書』'),
]

MODERN_EVENTS: list[Event] = [
    (1545, '1545', 'カルダーノ『アルス・マグナ』'),
    (1637, '1637', 'デカルトの解析幾何学'),
    (1654, '1654', 'パスカルとフェルマー：確率'),
    (1687, '1687', 'ニュートン『プリンキピア』'),
    (1736, '1736', 'オイラー：ケーニヒスベルクの橋'),
    (1801, '1801', 'ガウス『整数論の研究』'),
    (1829, '1829', '非ユークリッド幾何学'),
    (1832, '1832', 'ガロアの理論'),
    (1854, '1854', 'リーマン幾何学の講演'),
    (1874, '1874', 'カントールの集合論'),
    (1896, '1896', '素数定理'),
    (1900, '1900', 'ヒルベルトの 23 問題'),
    (1931, '1931', 'ゲーデルの不完全性定理'),
    (1933, '1933', '確率論の公理化'),
    (1936, '1936', 'チューリング機械'),
    (1976, '1976', '四色定理'),
    (1995, '1995', 'フェルマーの最終定理'),
    (2003, '2003 ごろ', 'ポアンカレ予想の解決'),
]

ANCIENT_ERAS: list[Era] = [
    (-2000, -600, 'エジプト・メソポタミア'),
    (-600, 500, 'ギリシア・中国'),
    (500, 1400, 'インド・イスラーム世界'),
    (1400, 1500, ''),
]

MODERN_ERAS: list[Era] = [
    (1500, 1600, 'ルネサンス'),
    (1600, 1700, '17 世紀'),
    (1700, 1800, '18 世紀'),
    (1800, 1900, '19 世紀'),
    (1900, 2000, '20 世紀'),
    (2000, 2030, '21 世紀'),
]

LEVELS = [1.0, -1.0, 2.3, -2.3, 3.6, -3.6]
BAND_COLORS = ['#eef2f7', '#f7f3ea']
STEM_COLOR = '#4a6fa5'
TEXT_COLOR = '#222222'


def draw_panel(ax: Axes, events: Sequence[Event], eras: Sequence[Era], xlim: tuple[float, float],
               ticks: Sequence[int], tick_labels: Sequence[str]) -> None:
    """1 段分の年表を描く."""
    top = 5.6
    for i, (start, end, name) in enumerate(eras):
        ax.axvspan(start, end, color=BAND_COLORS[i % 2], zorder=0)
        if name:
            ax.text((start + end) / 2, top - 0.2, name, ha='center', va='top', fontsize=10, color='#555555')
    ax.axhline(0, color='#888888', linewidth=1.2, zorder=1)
    for i, (year, year_label, text) in enumerate(events):
        level = LEVELS[i % len(LEVELS)]
        ax.plot([year, year], [0, level], color=STEM_COLOR, linewidth=0.8, zorder=2)
        ax.plot(year, 0, 'o', color=STEM_COLOR, markersize=5, zorder=3)
        va = 'bottom' if level > 0 else 'top'
        ax.text(year, level, f'{year_label}\n{text}' if level > 0 else f'{text}\n{year_label}',
                ha='center', va=va, fontsize=9, color=TEXT_COLOR, zorder=4,
                bbox={'boxstyle': 'round,pad=0.2', 'facecolor': 'white', 'edgecolor': 'none', 'alpha': 0.85})
    ax.set_xlim(*xlim)
    ax.set_ylim(-top, top)
    ax.set_yticks([])
    ax.set_xticks(list(ticks))
    ax.set_xticklabels(list(tick_labels))
    for side in ('left', 'right', 'top'):
        ax.spines[side].set_visible(False)


def timeline() -> Figure:
    """数学史の主な出来事を 2 段の年表で示す (上段は紀元前 2000〜1500 年、下段は 1500〜2025 年)."""
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(12, 11))
    ancient_ticks = list(range(-2000, 1501, 500))
    ancient_labels = [f'前 {-t}' if t < 0 else str(t) for t in ancient_ticks]
    draw_panel(ax1, ANCIENT_EVENTS, ANCIENT_ERAS, (-2050, 1550), ancient_ticks, ancient_labels)
    ax1.set_title('紀元前 2000 年〜西暦 1500 年', fontsize=12, loc='left')
    modern_ticks = list(range(1500, 2001, 50))
    draw_panel(ax2, MODERN_EVENTS, MODERN_ERAS, (1490, 2045), modern_ticks, [str(t) for t in modern_ticks])
    ax2.set_title('1500 年〜2025 年（上段と縮尺が異なる）', fontsize=12, loc='left')
    fig.tight_layout(h_pad=2.0)
    return fig


FIGURES: dict[str, Callable[[], Figure]] = {
    'ch22_timeline': timeline,
}
