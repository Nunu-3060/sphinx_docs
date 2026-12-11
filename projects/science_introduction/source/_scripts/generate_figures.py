"""本文で使う図を生成する.

conf.py からビルド開始時に呼び出される。単独で実行することもできる。

    python generate_figures.py

生成するものは次の 2 種類である。

1. 本文の説明用の図 (この中の関数で描く)
2. サンプルコード (examples) の実行結果の図
   (サンプルコードを --save 付きで実行して images/examples に保存する)

どちらも、出力ファイルが生成元より新しければ作り直さない。
"""

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import font_manager  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

SCRIPT = Path(__file__).resolve()
SOURCE_DIR = SCRIPT.parent.parent
EXAMPLES_DIR = SOURCE_DIR.parent / 'examples'

JAPANESE_FONTS = ['Yu Gothic', 'Meiryo', 'MS Gothic', 'Noto Sans CJK JP', 'IPAexGothic']


def select_fonts() -> list[str]:
    """インストールされている日本語フォントだけを選ぶ (無ければ既定のフォントを使う)."""
    installed = {font.name for font in font_manager.fontManager.ttflist}
    return [name for name in JAPANESE_FONTS if name in installed] + ['sans-serif']


plt.rcParams['font.family'] = select_fonts()
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100


# ---------------------------------------------------------------------------
# 第 3 章 科学の方法
# ---------------------------------------------------------------------------


def research_styles() -> Figure:
    """理論・実験・計算・データ駆動の 4 つの研究スタイルが加わってきた時期の模式図."""
    styles = [
        ('経験・観察', -3000, '古代の天文観測・博物学'),
        ('実験', 1600, 'ガリレオ以降の制御された実験'),
        ('理論', 1680, 'ニュートン以降の数学的な理論'),
        ('計算', 1945, '電子計算機によるシミュレーション'),
        ('データ駆動', 2000, '大量のデータからの発見'),
    ]
    fig, ax = plt.subplots(figsize=(8, 3.6))
    end = 2030
    for i, (name, start, note) in enumerate(styles):
        y = len(styles) - 1 - i
        left = max(start, 1400)
        ax.barh(y, end - left, left=left, height=0.55, color=f'C{i}', alpha=0.35)
        since = '古代から' if start < 1400 else f'{start} 年ごろから'
        ax.text(1405, y, f'{name}：{note}（{since}）', va='center', fontsize=9, color='black')
    ax.set_yticks([])
    ax.set_xlim(1380, end)
    ax.set_xlabel('西暦（年）')
    ax.set_title('研究スタイルは置き換わるのではなく、積み重なってきた')
    ax.grid(True, axis='x', alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 4 章 測定・誤差・統計
# ---------------------------------------------------------------------------


def accuracy_precision() -> Figure:
    """正確さ (系統誤差が小さい) と精密さ (偶然誤差が小さい) の模式図."""
    rng = np.random.default_rng(1)
    cases = [
        ('正確で精密', (0.0, 0.0), 0.12),
        ('正確だが精密でない', (0.0, 0.0), 0.45),
        ('精密だが正確でない', (0.9, 0.6), 0.12),
        ('正確でも精密でもない', (0.8, -0.6), 0.45),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(10, 2.9))
    for ax, (title, bias, spread) in zip(axes, cases):
        for radius, color in ((2.0, '#f2f2f2'), (1.5, '#dddddd'), (1.0, '#c8c8c8'), (0.5, '#b0b0b0')):
            ax.add_patch(Circle((0.0, 0.0), radius, facecolor=color, edgecolor='gray'))
        points = rng.normal(loc=bias, scale=spread, size=(12, 2))
        ax.plot(points[:, 0], points[:, 1], 'o', color='C3', markersize=5)
        ax.plot(0.0, 0.0, '+', color='black', markersize=12)
        ax.set_xlim(-2.1, 2.1)
        ax.set_ylim(-2.1, 2.1)
        ax.set_aspect('equal')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_title(title, fontsize=10)
    fig.suptitle('中心（+）が真の値、赤い点が測定値', fontsize=10)
    fig.tight_layout(rect=(0.0, 0.0, 1.0, 0.92))
    return fig


# ---------------------------------------------------------------------------
# 第 13 章 地球科学
# ---------------------------------------------------------------------------


def geologic_time() -> Figure:
    """地質年代 (累代) と生命の歴史の主な出来事."""
    eons = [
        ('冥王代', 4600, 4000, '#d9b38c'),
        ('太古代', 4000, 2500, '#e6c9a8'),
        ('原生代', 2500, 539, '#c8d9b0'),
        ('顕生代', 539, 0, '#a8cde6'),
    ]
    events = [
        (4600, '地球の誕生'),
        (3800, '生命の痕跡（諸説あり）'),
        (2400, '大酸化イベント'),
        (1800, '真核生物（諸説あり）'),
        (539, 'カンブリア爆発'),
        (252, 'ペルム紀末の大量絶滅'),
        (66, '恐竜（鳥類以外）の絶滅'),
        (0.3, 'ホモ・サピエンス'),
    ]
    fig, ax = plt.subplots(figsize=(9, 3.8))
    for name, start, end, color in eons:
        ax.axvspan(-start, -end, ymin=0.0, ymax=0.25, color=color)
        ax.text(-(start + end) / 2, 0.12, name, ha='center', va='center', fontsize=9)
    for i, (age, label) in enumerate(events):
        y = 0.35 + 0.08 * (i % 7)
        ax.plot([-age, -age], [0.25, y], color='gray', linewidth=0.8)
        ax.plot(-age, y, 'o', color='C3', markersize=4)
        ha = 'left' if age > 300 else 'right'
        ax.text(-age + (15 if ha == 'left' else -15), y, f'{label}（{age:g} 百万年前）', fontsize=8, va='center', ha=ha)
    ax.set_xlim(-4700, 100)
    ax.set_ylim(0.0, 0.95)
    ax.set_yticks([])
    ticks = np.arange(-4500, 1, 500)
    ax.set_xticks(ticks)
    ax.set_xticklabels([f'{-t / 1000:g}' for t in ticks])
    ax.set_xlabel('現在からの年代（十億年前）')
    ax.set_title('地球の歴史 46 億年の大部分は、肉眼で見える生物のいない時代だった')
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 14 章 天文学・宇宙科学
# ---------------------------------------------------------------------------


def cosmic_scale() -> Figure:
    """素粒子から宇宙までの長さのスケールと、主に扱う分野."""
    objects = [
        (1e-15, '陽子', '素粒子・原子核物理学'),
        (1e-10, '原子', '物理学・化学'),
        (2e-9, 'DNA の太さ', '化学・生物学'),
        (1e-7, 'ウイルス', '生物学'),
        (1e-5, '細胞', '生物学'),
        (1.7, '人間', '生物学・心理学'),
        (1.27e7, '地球の直径', '地球科学'),
        (1.39e9, '太陽の直径', '天文学'),
        (1.5e11, '地球と太陽の距離', '天文学'),
        (9.5e20, '天の川銀河の直径', '天文学'),
        (8.8e26, '観測可能な宇宙の直径', '宇宙論'),
    ]
    fig, ax = plt.subplots(figsize=(9, 5.0))
    exponents = [np.log10(size) for size, _, _ in objects]
    ax.hlines(0, -16, 28, color='gray')
    heights = [1.0, -1.0, 2.0, -2.0]
    for i, ((_, name, field), x) in enumerate(zip(objects, exponents)):
        y = heights[i % 4]
        ax.plot(x, 0, 'o', color='C0')
        ax.plot([x, x], [0, y * 0.8], color='gray', linewidth=0.8)
        ax.text(x, y * 0.85, f'{name}\n（{field}）', ha='center', va='bottom' if y > 0 else 'top', fontsize=8)
    ax.set_xlim(-16, 28)
    ax.set_ylim(-3.0, 3.0)
    ax.set_yticks([])
    ax.set_xticks(range(-15, 28, 5))
    ax.set_xticklabels([f'$10^{{{k}}}$' for k in range(-15, 28, 5)])
    ax.set_xlabel('大きさ [m]（対数目盛）')
    ax.set_title('自然は 40 桁以上の大きさにわたり、分野ごとに得意な範囲がある')
    for side in ('left', 'right', 'top'):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 19 章 古代から中世まで、付録 A 年表
# ---------------------------------------------------------------------------


TIMELINE_EVENTS: list[tuple[int, str, str]] = [
    (-1800, '数学', 'バビロニアの数表'),
    (-300, '数学', 'ユークリッド『原論』'),
    (-240, '物理学', 'アルキメデスの浮力の原理'),
    (150, '天文学', 'プトレマイオス『アルマゲスト』'),
    (830, '数学', 'フワーリズミーの代数学'),
    (1021, '物理学', 'イブン・アル＝ハイサム『光学の書』'),
    (1543, '天文学', 'コペルニクスの地動説'),
    (1609, '天文学', 'ケプラーの法則（第 1・第 2）'),
    (1687, '物理学', 'ニュートン『プリンキピア』'),
    (1789, '化学', 'ラヴォアジエの化学原論'),
    (1808, '化学', 'ドルトンの原子説'),
    (1859, '生物学', 'ダーウィン『種の起源』'),
    (1865, '物理学', 'マクスウェルの電磁気学'),
    (1869, '化学', 'メンデレーエフの周期表'),
    (1905, '物理学', '特殊相対性理論'),
    (1915, '地球科学', 'ウェゲナー『大陸と海洋の起源』'),
    (1925, '物理学', '量子力学の成立'),
    (1929, '天文学', 'ハッブルの宇宙膨張の発見'),
    (1931, '数学', 'ゲーデルの不完全性定理'),
    (1936, '計算機科学', 'チューリングの計算可能性'),
    (1948, '計算機科学', 'シャノンの情報理論'),
    (1953, '生物学', 'DNA の二重らせん構造'),
    (1965, '天文学', '宇宙マイクロ波背景放射の発見'),
    (1968, '地球科学', 'プレートテクトニクスの確立'),
    (2003, '生物学', 'ヒトゲノム計画の完了'),
    (2015, '物理学', '重力波の初観測'),
]

TIMELINE_FIELDS = ['数学', '計算機科学', '物理学', '化学', '天文学', '地球科学', '生物学']


def science_timeline() -> Figure:
    """主な分野ごとの科学史の年表 (1500 年以前は横軸を圧縮する)."""

    def position(year: int) -> float:
        # 1500 年より前は 10 分の 1 に圧縮して表示する
        return 1500.0 + (year - 1500) / 10.0 if year < 1500 else float(year)

    events = sorted(TIMELINE_EVENTS)
    fig, ax = plt.subplots(figsize=(10, 8))
    for i, (year, field, label) in enumerate(events):
        y = len(events) - 1 - i
        x = position(year)
        color = f'C{TIMELINE_FIELDS.index(field)}'
        ax.plot(x, y, 'o', color=color, markersize=6)
        year_text = f'前 {-year} 年ごろ' if year < 0 else f'{year} 年'
        ax.text(x - 8, y, f'{label}（{year_text}）', fontsize=8, ha='right', va='center')
    for row, field in enumerate(TIMELINE_FIELDS):
        ax.plot([], [], 'o', color=f'C{row}', label=field)
    ax.axvline(1500, color='gray', linestyle='--', linewidth=0.8)
    ax.text(1510, len(events) - 0.6, '← 1500 年以前は横軸を 1/10 に圧縮', ha='left', fontsize=8, color='gray')
    ticks_years = [-1500, -500, 500, 1500, 1600, 1700, 1800, 1900, 2000]
    ax.set_xticks([position(y) for y in ticks_years])
    ax.set_xticklabels([f'前 {-y}' if y < 0 else str(y) for y in ticks_years], fontsize=8)
    ax.set_yticks([])
    ax.set_ylim(-1.0, len(events))
    ax.set_xlim(position(-3800), 2040)
    ax.set_xlabel('西暦（年）')
    ax.set_title('科学史の主な出来事')
    ax.legend(loc='lower left', fontsize=8, ncol=2)
    ax.grid(True, axis='x', alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 22 章 20 世紀から現在まで
# ---------------------------------------------------------------------------


def publication_growth() -> Figure:
    """科学論文の数が指数関数的に増えることを示す模式図 (実データではない)."""
    years = np.linspace(1700, 2020, 400)
    doubling = 15.0  # プライス (1963) が推定した倍増期間の目安 [年]
    count = 10.0 * 2.0 ** ((years - 1700) / doubling)
    fig, (ax_lin, ax_log) = plt.subplots(1, 2, figsize=(9, 3.6))
    ax_lin.plot(years, count, color='C0')
    ax_lin.set_title('線形目盛')
    ax_lin.set_xlabel('西暦（年）')
    ax_lin.set_ylabel('論文数（相対値）')
    ax_lin.grid(True, alpha=0.4)
    ax_log.semilogy(years, count, color='C0')
    ax_log.set_title('対数目盛では直線になる')
    ax_log.set_xlabel('西暦（年）')
    ax_log.grid(True, which='both', alpha=0.4)
    fig.suptitle('倍増期間 15 年の指数関数的な増加（模式図）', fontsize=10)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 生成処理
# ---------------------------------------------------------------------------


FIGURES: dict[str, Callable[[], Figure]] = {
    'research_styles': research_styles,
    'accuracy_precision': accuracy_precision,
    'geologic_time': geologic_time,
    'cosmic_scale': cosmic_scale,
    'science_timeline': science_timeline,
    'publication_growth': publication_growth,
}


def is_up_to_date(output: Path, *sources: Path) -> bool:
    """出力ファイルがすべての生成元より新しければ True を返す."""
    if not output.exists():
        return False
    mtime = output.stat().st_mtime
    return all(mtime > source.stat().st_mtime for source in sources)


def generate_document_figures(out_dir: Path) -> int:
    """本文の説明用の図を生成し、生成した数を返す."""
    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for name, function in FIGURES.items():
        output = out_dir / f'{name}.png'
        if is_up_to_date(output, SCRIPT):
            continue
        fig = function()
        fig.savefig(output)
        plt.close(fig)
        count += 1
    return count


def generate_example_figures(out_dir: Path) -> int:
    """サンプルコードを --save 付きで実行して結果の図を保存し、生成した数を返す."""
    out_dir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, MPLBACKEND='Agg')
    count = 0
    for script in sorted(EXAMPLES_DIR.glob('*.py')):
        output = out_dir / f'{script.stem}.png'
        if is_up_to_date(output, script):
            continue
        subprocess.run([sys.executable, str(script), '--save'], cwd=out_dir, env=env, check=True,
                       stdout=subprocess.DEVNULL)
        count += 1
    return count


def main(out_dir: Path = SOURCE_DIR / 'images') -> None:
    """すべての図を生成する."""
    documents = generate_document_figures(out_dir)
    examples = generate_example_figures(out_dir / 'examples')
    print(f'generated: {documents} document figures, {examples} example figures')


if __name__ == '__main__':
    main()
