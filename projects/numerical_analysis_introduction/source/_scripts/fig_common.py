"""図の生成スクリプトで共通に使う設定と関数.

各図のスクリプト（fig_chNN_*.py）は create_figure() で matplotlib の Figure を返し、
動画のスクリプト（anim_chNN_*.py）は create_animation(path) で mp4 を書き出す。
フォントなどの見た目は build_assets.py が setup_style() で事前に設定する。
"""

from __future__ import annotations

import matplotlib
from cycler import cycler
from matplotlib.axes import Axes

# 図で使う色（系列の順に使う）。色覚の多様性に配慮した組み合わせにしている。
BLUE = "#1f77b4"
ORANGE = "#ff7f0e"
GREEN = "#2ca02c"
RED = "#d62728"
PURPLE = "#9467bd"
BROWN = "#8c564b"
GRAY = "#7f7f7f"
COLORS = [BLUE, ORANGE, GREEN, RED, PURPLE, BROWN, GRAY]

# 図の標準の大きさ（インチ）
WIDTH = 6.4
HEIGHT = 4.0


def setup_style() -> None:
    """日本語を表示できるフォントなど、全図に共通の見た目を設定する."""
    matplotlib.rcParams.update(
        {
            "font.family": ["Meiryo", "Yu Gothic", "MS Gothic", "DejaVu Sans"],
            "mathtext.fontset": "cm",
            "axes.unicode_minus": False,
            "axes.grid": True,
            "grid.alpha": 0.3,
            "axes.prop_cycle": cycler(color=COLORS),
            "figure.figsize": (WIDTH, HEIGHT),
            "figure.dpi": 100,
            "savefig.dpi": 150,
            "legend.fontsize": 9,
            "svg.hashsalt": "numerical_analysis_introduction",
        }
    )


def loglog_slope(ax: Axes, x0: float, y0: float, slope: float, length: float = 10.0, label: str = "") -> None:
    """両対数グラフに傾き slope の参照線を描く（収束次数を読み取るための目安）.

    Args:
        ax: 描画先の Axes。
        x0: 参照線の始点の x 座標。
        y0: 参照線の始点の y 座標。
        slope: 参照線の傾き。
        length: 参照線の x 方向の長さ（倍率）。
        label: 凡例に表示する文字列。
    """
    x1 = x0 * length
    y1 = y0 * length**slope
    ax.plot([x0, x1], [y0, y1], color=GRAY, linestyle="--", linewidth=1.0, label=label or None)
