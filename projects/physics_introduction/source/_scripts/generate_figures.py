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
import numpy.typing as npt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402
from matplotlib.patches import FancyArrowPatch, Polygon, Rectangle  # noqa: E402

FloatArray = npt.NDArray[np.float64]

SCRIPT = Path(__file__).resolve()
SOURCE_DIR = SCRIPT.parent.parent
EXAMPLES_DIR = SOURCE_DIR.parent / 'examples'

plt.rcParams['font.family'] = ['Yu Gothic', 'Meiryo', 'MS Gothic', 'sans-serif']
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['figure.dpi'] = 100

# 物理定数 (SI の定義値)
H = 6.62607015e-34  # プランク定数 [J s]
C = 2.99792458e8  # 光速 [m/s]
K_B = 1.380649e-23  # ボルツマン定数 [J/K]


# ---------------------------------------------------------------------------
# 第 3 章 物理量と単位
# ---------------------------------------------------------------------------


def pendulum_period() -> Figure:
    """振り子の長さと周期の関係 (両対数グラフで傾きが 1/2 になる)."""
    g = 9.80665
    length = np.logspace(-2, 2, 100)
    period = 2.0 * np.pi * np.sqrt(length / g)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.loglog(length, period, label=r'$T = 2\pi\sqrt{L/g}$')
    for value in (0.25, 1.0, 4.0):
        t = 2.0 * np.pi * np.sqrt(value / g)
        ax.plot(value, t, 'o', color='C1')
        ax.annotate(f'L = {value} m\nT = {t:.2f} s', (value, t), textcoords='offset points', xytext=(8, -26))
    ax.set_xlabel('振り子の長さ L [m]')
    ax.set_ylabel('周期 T [s]')
    ax.set_title('長さを 4 倍にすると周期は 2 倍になる')
    ax.grid(True, which='both', alpha=0.4)
    ax.legend()
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 4 章 物理学の地図
# ---------------------------------------------------------------------------


def length_scale() -> Figure:
    """長さのスケールと、代表的な対象・分野の対応."""
    objects = [
        (1.6e-35, 'プランク長'),
        (8.4e-16, '陽子'),
        (1e-10, '原子'),
        (1e-7, 'ウイルス'),
        (1e-5, '細胞'),
        (1.7, '人'),
        (1.3e7, '地球'),
        (1.4e9, '太陽'),
        (3e11, '地球の公転軌道'),
        (9.5e15, '1 光年'),
        (1e21, '天の川銀河'),
        (8.8e26, '観測可能な宇宙'),
    ]
    fields = [
        (1e-19, 1e-15, '素粒子物理'),
        (1e-15, 1e-14, '原子核物理'),
        (1e-11, 1e-9, '原子・分子物理'),
        (1e-10, 1e0, '物性物理'),
        (1e-6, 1e9, '古典力学・電磁気学・熱力学'),
        (1e6, 1e22, '宇宙物理'),
        (1e22, 1e27, '宇宙論'),
    ]
    fig, ax = plt.subplots(figsize=(10, 4.6))
    for i, (size, name) in enumerate(objects):
        y = 0.8 + 0.45 * (i % 3)
        ax.plot([size, size], [0.0, y], color='gray', linewidth=0.8)
        ax.plot(size, 0.0, 'o', color='C0')
        ax.text(size, y + 0.05, name, ha='center', va='bottom', fontsize=9)
    for i, (low, high, name) in enumerate(fields):
        y = -0.5 - 0.42 * i
        ax.plot([low, high], [y, y], linewidth=8, solid_capstyle='butt', color=f'C{i + 1}', alpha=0.8)
        ax.text(high * 3, y, name, va='center', fontsize=9)
    ax.set_xscale('log')
    ax.set_xlim(1e-36, 1e33)
    ax.set_ylim(-3.6, 2.2)
    ax.set_yticks([])
    ax.set_xticks([10.0**k for k in range(-35, 31, 5)])
    ax.set_xlabel('長さ [m]')
    for side in ('left', 'right', 'top'):
        ax.spines[side].set_visible(False)
    ax.axhline(0.0, color='black', linewidth=0.8)
    fig.tight_layout()
    return fig


def theory_map() -> Figure:
    """対象の大きさと速さによって、使うべき理論がどう変わるかを示す模式図."""
    fig, ax = plt.subplots(figsize=(7, 5))
    boundary_size = 1e-9  # 量子効果が目立ち始めるおおよその大きさ [m]
    boundary_speed = 0.1  # 相対論効果が目立ち始めるおおよその速さ (v/c)
    regions = [
        (1e-9, 1e3, 1e-6, 0.1, '古典力学\n(ニュートン力学)', 'C0'),
        (1e-9, 1e3, 0.1, 1.0, '特殊相対性理論', 'C1'),
        (1e-18, 1e-9, 1e-6, 0.1, '量子力学', 'C2'),
        (1e-18, 1e-9, 0.1, 1.0, '場の量子論\n(相対論的量子力学)', 'C3'),
    ]
    for x0, x1, y0, y1, name, color in regions:
        ax.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, color=color, alpha=0.25))
        ax.text(np.sqrt(x0 * x1), np.sqrt(y0 * y1), name, ha='center', va='center', fontsize=11)
    ax.axvline(boundary_size, color='gray', linestyle='--')
    ax.axhline(boundary_speed, color='gray', linestyle='--')
    ax.set_xscale('log')
    ax.set_yscale('log')
    ax.set_xlim(1e-18, 1e3)
    ax.set_ylim(1e-6, 1.0)
    ax.set_xlabel('対象の大きさ [m]')
    ax.set_ylabel('速さ v / c')
    ax.set_title('境界はおおよその目安で、実際にはなめらかにつながる', fontsize=10)
    fig.tight_layout()
    return fig


def cgh_cube() -> Figure:
    """c, ħ, G の立方体 (理論の位置づけ)."""
    # 斜投影: 1/c 軸 = 右、G 軸 = 上、ħ 軸 = 右上奥
    def project(p: tuple[float, float, float]) -> tuple[float, float]:
        inv_c, hbar, grav = p
        return inv_c * 4.0 + hbar * 1.8, grav * 3.2 + hbar * 1.4

    vertices: dict[tuple[float, float, float], str] = {
        (0, 0, 0): 'ニュートン力学',
        (1, 0, 0): '特殊相対性理論',
        (0, 1, 0): '量子力学',
        (0, 0, 1): 'ニュートンの重力理論',
        (1, 1, 0): '場の量子論',
        (1, 0, 1): '一般相対性理論',
        (0, 1, 1): '重力下の\n非相対論的量子力学',
        (1, 1, 1): '量子重力理論\n(未完成)',
    }
    fig, ax = plt.subplots(figsize=(8, 6))
    keys = list(vertices)
    for a in keys:
        for b in keys:
            if sum(abs(i - j) for i, j in zip(a, b)) == 1 and a < b:
                (xa, ya), (xb, yb) = project(a), project(b)
                ax.plot([xa, xb], [ya, yb], color='gray', linewidth=1.0, zorder=1)
    for vertex, name in vertices.items():
        x, y = project(vertex)
        color = 'C3' if vertex == (1, 1, 1) else 'C0'
        ax.plot(x, y, 'o', color=color, markersize=9, zorder=2)
        ax.text(x, y + 0.22, name, ha='center', va='bottom', fontsize=10, zorder=3)
    # 軸の意味を辺に沿って書く (原点はニュートン力学)
    edge_labels = [((0.5, 0, 0), (0.0, -0.55), '1/c の効果 →'),
                   ((0, 0.5, 0), (0.55, -0.15), 'ħ の効果 →'),
                   ((0, 0, 0.5), (-0.95, 0.0), 'G の効果\n↑')]
    for point, (dx, dy), label in edge_labels:
        x, y = project(point)
        ax.text(x + dx, y + dy, label, fontsize=11, ha='center', va='center', color='dimgray')
    ax.set_xlim(-1.5, 7.5)
    ax.set_ylim(-0.8, 5.6)
    ax.set_aspect('equal')
    ax.axis('off')
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 6 章 振動と波動
# ---------------------------------------------------------------------------


def standing_wave() -> Figure:
    """定在波 (左右に進む同じ波の重ね合わせ) の時間変化."""
    x = np.linspace(0.0, 2.0, 500)
    k = 2.0 * np.pi
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for phase in np.linspace(0.0, np.pi, 7)[:-1]:
        ax.plot(x, np.sin(k * x) * np.cos(phase), color='C0', alpha=0.3 + 0.7 * np.cos(phase) ** 2)
    nodes = np.arange(0.0, 2.01, 0.5)
    ax.plot(nodes, np.zeros_like(nodes), 'o', color='C3', label='節 (振動しない点)')
    antinodes = np.arange(0.25, 2.0, 0.5)
    ax.plot(antinodes, np.zeros_like(antinodes), 's', color='C2', label='腹 (振幅が最大の点)')
    ax.set_xlabel('位置 x / 波長')
    ax.set_ylabel('変位')
    ax.legend(loc='upper right', fontsize=9)
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


def fourier_square() -> Figure:
    """正弦波の重ね合わせによる矩形波の近似 (フーリエ級数)."""
    t = np.linspace(0.0, 2.0, 2000)
    square = np.sign(np.sin(2.0 * np.pi * t))
    fig, ax = plt.subplots(figsize=(7, 3.8))
    ax.plot(t, square, color='black', linewidth=1.0, label='矩形波')
    for terms in (1, 3, 15):
        y = np.zeros_like(t)
        for n in range(terms):
            k = 2 * n + 1
            y += 4.0 / np.pi * np.sin(2.0 * np.pi * k * t) / k
        ax.plot(t, y, label=f'奇数倍音を {terms} 個重ねたもの')
    ax.set_xlabel('時間 / 周期')
    ax.set_ylabel('振幅')
    ax.legend(fontsize=8, loc='lower left')
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 7 章 連続体力学と流体力学
# ---------------------------------------------------------------------------


def pipe_flow() -> Figure:
    """円管内の流れの速度分布 (層流と乱流)."""
    r = np.linspace(-1.0, 1.0, 401)
    laminar = 1.0 - r**2
    turbulent = (1.0 - np.abs(r)) ** (1.0 / 7.0)
    fig, ax = plt.subplots(figsize=(6, 4))
    ax.plot(laminar, r, label='層流 (放物線)')
    ax.plot(turbulent, r, label='乱流 (1/7 乗則による近似)')
    ax.axhline(1.0, color='black', linewidth=2)
    ax.axhline(-1.0, color='black', linewidth=2)
    ax.set_xlabel('流速 / 中心の流速')
    ax.set_ylabel('中心からの距離 / 管の半径')
    ax.set_xlim(0.0, 1.1)
    ax.legend(fontsize=9, loc='center left')
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 8 章 熱力学
# ---------------------------------------------------------------------------


def carnot_cycle() -> Figure:
    """理想気体のカルノーサイクルの p-V 図."""
    gamma = 1.4  # 2 原子分子の理想気体の比熱比
    n_r = 1.0  # 物質量 x 気体定数 (nR) = 1 J/K とする
    t_hot, t_cold = 500.0, 300.0
    va = 1.0
    vb = 2.0
    vc = vb * (t_hot / t_cold) ** (1.0 / (gamma - 1.0))
    vd = va * (t_hot / t_cold) ** (1.0 / (gamma - 1.0))

    def isotherm(v0: float, v1: float, t: float) -> tuple[FloatArray, FloatArray]:
        v = np.linspace(v0, v1, 100)
        return v, n_r * t / v

    def adiabat(v0: float, v1: float, t0: float) -> tuple[FloatArray, FloatArray]:
        v = np.linspace(v0, v1, 100)
        p0 = n_r * t0 / v0
        return v, p0 * (v0 / v) ** gamma

    segments = [
        (isotherm(va, vb, t_hot), 'A→B 等温膨張 (高温熱源から熱を受け取る)'),
        (adiabat(vb, vc, t_hot), 'B→C 断熱膨張 (温度が下がる)'),
        (isotherm(vc, vd, t_cold), 'C→D 等温圧縮 (低温熱源に熱を捨てる)'),
        (adiabat(vd, va, t_cold), 'D→A 断熱圧縮 (温度が上がる)'),
    ]
    fig, ax = plt.subplots(figsize=(7, 4.6))
    xs: list[float] = []
    ys: list[float] = []
    for (v, p), label in segments:
        ax.plot(v, p, linewidth=2, label=label)
        xs.extend(v.tolist())
        ys.extend(p.tolist())
    ax.add_patch(Polygon(np.column_stack([xs, ys]), closed=True, color='C0', alpha=0.12))
    for name, v in zip('ABCD', (va, vb, vc, vd)):
        t = t_hot if name in 'AB' else t_cold
        ax.annotate(name, (v, n_r * t / v), textcoords='offset points', xytext=(6, 6), fontsize=12)
    ax.text(2.4, 175.0, '囲まれた面積 = 1 サイクルで外にする仕事', fontsize=9)
    ax.set_xlabel('体積 V (相対値)')
    ax.set_ylabel('圧力 p (相対値)')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 9 章 電磁気学
# ---------------------------------------------------------------------------


def wavelength_to_frequency(value: npt.ArrayLike) -> npt.ArrayLike:
    """波長と振動数を相互に変換する (f = c / lambda、逆変換も同じ形)。0 は避ける."""
    array = np.asarray(value, dtype=np.float64)
    return C / np.where(array == 0.0, np.inf, array)


def em_spectrum() -> Figure:
    """電磁波の波長による分類."""
    bands = [
        (1e0, 1e4, '電波'),
        (1e-3, 1e0, 'マイクロ波'),
        (7.8e-7, 1e-3, '赤外線'),
        (3.8e-7, 7.8e-7, '可視光'),
        (1e-8, 3.8e-7, '紫外線'),
        (1e-11, 1e-8, 'X 線'),
        (1e-14, 1e-11, 'γ 線'),
    ]
    fig, ax = plt.subplots(figsize=(10, 3.2))
    for i, (low, high, name) in enumerate(bands):
        ax.add_patch(Rectangle((low, 0.0), high - low, 1.0, color=f'C{i}', alpha=0.35))
        y = 1.15 if name != '可視光' else 1.45
        ax.text(np.sqrt(low * high), y, name, ha='center', fontsize=10)
    # 可視光は虹色で塗る
    wavelengths = np.linspace(3.8e-7, 7.8e-7, 60)
    cmap = plt.get_cmap('nipy_spectral')
    for w0, w1 in zip(wavelengths[:-1], wavelengths[1:]):
        ax.add_patch(Rectangle((w0, 0.0), w1 - w0, 1.0, color=cmap(0.1 + 0.75 * (w0 - 3.8e-7) / 4e-7)))
    # (波長, 名前, 文字の x 位置)
    examples = [(3e2, 'AM ラジオ', 3e2), (3e-1, '携帯電話', 1e1), (1.2e-1, '電子レンジ', 1e-2),
                (1e-5, '体温の熱放射', 1e-5), (1e-10, 'レントゲン', 1e-10), (1e-12, '原子核から', 1e-12)]
    for wl, name, text_x in examples:
        ax.annotate(name, (wl, 0.0), xytext=(text_x, -0.6), ha='center', fontsize=8,
                    arrowprops={'arrowstyle': '->', 'color': 'gray'})
    ax.set_xscale('log')
    ax.set_xlim(1e-14, 1e4)
    ax.set_ylim(-1.0, 1.8)
    ax.set_yticks([])
    ax.set_xlabel('波長 [m]')
    secondary = ax.secondary_xaxis('top', functions=(wavelength_to_frequency, wavelength_to_frequency))
    secondary.set_xlabel('振動数 [Hz]')
    for side in ('left', 'right'):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 10 章 光学
# ---------------------------------------------------------------------------


def refraction() -> Figure:
    """スネルの法則による入射角と屈折角の関係と全反射."""
    n_glass = 1.5
    incidence = np.linspace(0.0, 90.0, 500)
    air_to_glass = np.degrees(np.arcsin(np.sin(np.radians(incidence)) / n_glass))
    critical = float(np.degrees(np.arcsin(1.0 / n_glass)))
    inside = incidence[incidence <= critical]
    glass_to_air = np.degrees(np.arcsin(np.clip(n_glass * np.sin(np.radians(inside)), -1.0, 1.0)))
    fig, ax = plt.subplots(figsize=(6.5, 4.2))
    ax.plot(incidence, air_to_glass, label='空気 → ガラス (n = 1.5)')
    ax.plot(inside, glass_to_air, label='ガラス → 空気')
    ax.axvspan(critical, 90.0, color='C3', alpha=0.15)
    ax.text(critical + 2.0, 20.0, f'全反射\n(臨界角 {critical:.1f}° 以上)', fontsize=10)
    ax.plot([0, 90], [0, 90], color='gray', linestyle=':', linewidth=0.8)
    ax.set_xlabel('入射角 [°]')
    ax.set_ylabel('屈折角 [°]')
    ax.set_xlim(0, 90)
    ax.set_ylim(0, 92)
    ax.legend(fontsize=9, loc='upper left')
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 11 章 特殊相対性理論
# ---------------------------------------------------------------------------


def spacetime_diagram() -> Figure:
    """時空図 (ミンコフスキー図)."""
    fig, ax = plt.subplots(figsize=(5.8, 5.8))
    s = np.linspace(-3.0, 3.0, 2)
    ax.fill_between(s, np.abs(s), 3.0, color='C1', alpha=0.12)
    ax.fill_between(s, -3.0, -np.abs(s), color='C0', alpha=0.12)
    ax.plot(s, s, color='C1', linewidth=1.2)
    ax.plot(s, -s, color='C1', linewidth=1.2)
    ax.text(-0.55, 1.6, '未来', fontsize=11)
    ax.text(0.15, -2.5, '過去', fontsize=11)
    ax.text(1.9, 0.3, '別の場所\n(因果関係を\n持てない)', fontsize=9)
    ax.text(2.0, 2.3, '光の世界線\n(x = ct)', fontsize=9, color='C1')
    beta = 0.5
    t = np.linspace(0.0, 2.8, 2)
    ax.plot(beta * t, t, color='C2', linewidth=2, label="v = 0.5c で動く人の世界線 (= ct' 軸)")
    ax.plot(t, beta * t, color='C2', linewidth=1, linestyle='--', label="動く人にとっての同時刻 (= x' 軸)")
    ax.plot([0, 0], [0, 2.8], color='C0', linewidth=2, label='静止した人の世界線 (= ct 軸)')
    ax.plot(0, 0, 'ko')
    ax.text(0.08, -0.25, '今ここ', fontsize=9)
    ax.set_xlim(-3, 3)
    ax.set_ylim(-3, 3)
    ax.set_aspect('equal')
    ax.set_xlabel('x')
    ax.set_ylabel('ct')
    ax.axhline(0, color='black', linewidth=0.5)
    ax.axvline(0, color='black', linewidth=0.5)
    ax.legend(fontsize=7.5, loc='upper left')
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 13 章 量子力学
# ---------------------------------------------------------------------------


def planck(wavelength: FloatArray, temperature: float) -> FloatArray:
    """プランクの放射式 (分光放射輝度) [W / (m^2 sr m)]."""
    x = H * C / (wavelength * K_B * temperature)
    return 2.0 * H * C**2 / wavelength**5 / np.expm1(x)


def blackbody() -> Figure:
    """黒体放射のスペクトルと古典論 (レイリー・ジーンズの式) の比較."""
    wavelength = np.linspace(50e-9, 3000e-9, 600)
    fig, ax = plt.subplots(figsize=(7, 4.2))
    for temperature in (3000.0, 4000.0, 5000.0, 6000.0):
        ax.plot(wavelength * 1e9, planck(wavelength, temperature) / 1e12, label=f'{temperature:.0f} K')
    rayleigh_jeans = 2.0 * C * K_B * 5000.0 / wavelength**4
    ax.plot(wavelength * 1e9, rayleigh_jeans / 1e12, color='black', linestyle='--',
            label='古典論 (5000 K、レイリー・ジーンズの式)')
    ax.axvspan(380, 780, color='gold', alpha=0.15)
    ax.text(420, 120, '可視光', fontsize=9)
    ax.set_ylim(0.0, 140.0)
    ax.set_xlabel('波長 [nm]')
    ax.set_ylabel(r'分光放射輝度 [$\mathrm{kW\,m^{-2}\,sr^{-1}\,nm^{-1}}$]')
    ax.legend(fontsize=8)
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 14 章 統計力学
# ---------------------------------------------------------------------------


def maxwell_3d() -> Figure:
    """窒素分子の速さの分布 (マクスウェル–ボルツマン分布)."""
    mass = 28.0e-3 / 6.02214076e23  # 窒素分子 1 個の質量 [kg]
    v = np.linspace(0.0, 2000.0, 500)
    fig, ax = plt.subplots(figsize=(6.5, 4))
    for temperature in (100.0, 300.0, 1000.0):
        a = mass / (2.0 * K_B * temperature)
        f = 4.0 * np.pi * (a / np.pi) ** 1.5 * v**2 * np.exp(-a * v**2)
        ax.plot(v, f * 1e3, label=f'{temperature:.0f} K')
    ax.set_xlabel('速さ [m/s]')
    ax.set_ylabel('確率密度 [1 / (km/s)]')
    ax.set_title('窒素分子の速さの分布')
    ax.legend()
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


def quantum_statistics() -> Figure:
    """フェルミ–ディラック分布、ボース–アインシュタイン分布、ボルツマン分布の比較."""
    x = np.linspace(-3.0, 4.0, 500)  # (E - mu) / kT
    fig, ax = plt.subplots(figsize=(6.5, 4))
    ax.plot(x, 1.0 / (np.exp(x) + 1.0), label='フェルミ–ディラック分布')
    xb = x[x > 0.05]
    ax.plot(xb, 1.0 / (np.exp(xb) - 1.0), label='ボース–アインシュタイン分布')
    ax.plot(x, np.exp(-x), label='ボルツマン分布', linestyle='--')
    ax.set_ylim(0.0, 2.0)
    ax.set_xlabel(r'$(E - \mu) / kT$')
    ax.set_ylabel('1 つの状態を占める平均の粒子数')
    ax.legend(fontsize=9)
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 15 章 原子・分子物理
# ---------------------------------------------------------------------------


def hydrogen_levels() -> Figure:
    """水素原子のエネルギー準位とスペクトル系列."""
    fig, ax = plt.subplots(figsize=(7, 5))
    levels = {n: -13.6057 / n**2 for n in range(1, 8)}
    for n, e in levels.items():
        ax.plot([0.0, 10.0], [e, e], color='black', linewidth=1.0)
        if n <= 4:
            ax.text(10.2, e, f'n = {n}  ({e:.2f} eV)', va='center', fontsize=9)
    ax.plot([0.0, 10.0], [0.0, 0.0], color='gray', linestyle='--')
    ax.text(10.2, 0.25, '電離 (0 eV)', va='bottom', fontsize=9)
    series = [('ライマン系列 (紫外線)', 1, 1.0, 'C4'), ('バルマー系列 (可視光を含む)', 2, 4.0, 'C3'),
              ('パッシェン系列 (赤外線)', 3, 7.5, 'C1')]
    for name, lower, x0, color in series:
        for i, upper in enumerate(range(lower + 1, lower + 5)):
            x = x0 + 0.45 * i
            ax.add_patch(FancyArrowPatch((x, levels[upper]), (x, levels[lower]), arrowstyle='->',
                                         mutation_scale=10, color=color))
        ax.text(x0 + 0.6, levels[lower] - 0.5, name, ha='center', va='top', fontsize=9, color=color)
    ax.set_xlim(0.0, 13.5)
    ax.set_ylim(-15.5, 1.2)
    ax.set_xticks([])
    ax.set_ylabel('エネルギー [eV]')
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 16 章 物性物理
# ---------------------------------------------------------------------------


def band_schematic() -> Figure:
    """金属・半導体・絶縁体のバンド構造の模式図."""
    fig, axes = plt.subplots(1, 3, figsize=(9, 4.2), sharey=True)
    cases = [
        ('金属', [(0.0, 3.0, 1.8)], 1.8),
        ('半導体', [(0.0, 2.0, 2.0), (3.1, 5.0, 3.1)], 2.55),
        ('絶縁体', [(0.0, 1.2, 1.2), (4.8, 6.0, 4.8)], 3.0),
    ]
    for ax, (name, bands, fermi) in zip(axes, cases):
        for bottom, top, filled_to in bands:
            ax.add_patch(Rectangle((0.2, bottom), 0.6, top - bottom, fill=False, linewidth=1.5))
            ax.add_patch(Rectangle((0.2, bottom), 0.6, filled_to - bottom, color='C0', alpha=0.5))
        if len(bands) == 2:
            ax.annotate('', (0.9, bands[1][0]), (0.9, bands[0][1]), arrowprops={'arrowstyle': '<->'})
            ax.text(0.95, (bands[0][1] + bands[1][0]) / 2.0 + 0.25, 'バンド\nギャップ', fontsize=9, va='bottom')
        ax.axhline(fermi, color='C3', linestyle='--', linewidth=1.0)
        ax.set_title(name)
        ax.set_xlim(0.0, 1.4)
        ax.set_xticks([])
    axes[0].text(0.22, 1.85, 'フェルミ準位', color='C3', fontsize=8)
    axes[0].set_ylabel('電子のエネルギー (模式的)')
    axes[0].set_ylim(-0.3, 6.5)
    axes[0].set_yticks([])
    fig.text(0.5, 0.02, '塗りつぶした部分: 電子で占められた状態', ha='center', fontsize=9)
    fig.tight_layout(rect=(0.0, 0.05, 1.0, 1.0))
    return fig


# ---------------------------------------------------------------------------
# 第 17 章 原子核物理と素粒子物理
# ---------------------------------------------------------------------------


def binding_energy() -> Figure:
    """核子 1 個あたりの結合エネルギー (ワイツゼッカーの質量公式と実測値)."""
    a_v, a_s, a_c, a_a = 15.8, 18.3, 0.714, 23.2  # [MeV]
    mass_number = np.arange(10, 251).astype(float)
    proton = mass_number / (2.0 + 0.0153 * mass_number ** (2.0 / 3.0))  # 安定な原子核のおおよその陽子数
    binding = (a_v * mass_number - a_s * mass_number ** (2.0 / 3.0)
               - a_c * proton**2 / mass_number ** (1.0 / 3.0)
               - a_a * (mass_number - 2.0 * proton) ** 2 / mass_number)
    measured = [('²H', 2, 1.112), ('⁴He', 4, 7.074), ('⁶Li', 6, 5.332), ('¹²C', 12, 7.680),
                ('¹⁶O', 16, 7.976), ('⁵⁶Fe', 56, 8.790), ('¹²⁰Sn', 120, 8.505),
                ('²⁰⁸Pb', 208, 7.868), ('²³⁸U', 238, 7.570)]
    fig, ax = plt.subplots(figsize=(7, 4.3))
    ax.plot(mass_number, binding / mass_number, label='ワイツゼッカーの質量公式')
    for name, a, b in measured:
        ax.plot(a, b, 'o', color='C1')
        ax.annotate(name, (a, b), textcoords='offset points', xytext=(4, -12), fontsize=9)
    ax.annotate('', (45, 7.4), xytext=(8, 4.2), arrowprops={'arrowstyle': '->', 'color': 'C2', 'linewidth': 2})
    ax.text(30, 4.6, '核融合\n(軽い核がくっつく)', fontsize=9, color='C2')
    ax.annotate('', (115, 7.6), xytext=(235, 6.8), arrowprops={'arrowstyle': '->', 'color': 'C3', 'linewidth': 2})
    ax.text(140, 5.6, '核分裂\n(重い核が割れる)', fontsize=9, color='C3')
    ax.text(110, 2.0, 'どちらも核子 1 個あたりの結合エネルギーが\n大きくなる向きに進み、その差が放出される', fontsize=9)
    ax.set_xlabel('質量数 A')
    ax.set_ylabel('核子 1 個あたりの結合エネルギー [MeV]')
    ax.set_ylim(0.0, 9.5)
    ax.legend(fontsize=9, loc='lower right')
    ax.grid(True, alpha=0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 18 章 宇宙物理と宇宙論
# ---------------------------------------------------------------------------


def cosmic_history() -> Figure:
    """宇宙の歴史 (ビッグバンからの経過時間)."""
    year = 3.156e7
    # (時刻 [s], 説明, 上下 (+1 / -1), 文字の x 位置 [s])
    events = [
        (5.4e-44, 'プランク時間\n(既知の物理が使えなくなる)', 1, 5.4e-44),
        (1e-34, 'インフレーション\n(とする説が有力)', -1, 1e-34),
        (1e-11, '電弱対称性の破れ', 1, 1e-11),
        (1e-5, '陽子・中性子が\nできる', -1, 1e-5),
        (180.0, '軽い原子核の合成\n(ビッグバン元素合成)', 1, 180.0),
        (3.8e5 * year, '原子ができ、光が直進できる\n(宇宙背景放射)', -1, 1e9),
        (2e8 * year, '最初の恒星', 1, 1e14),
        (9.2e9 * year, '太陽系の誕生', -1, 1e19),
        (1.38e10 * year, '現在\n(138 億年)', 1, 1e20),
    ]
    fig, ax = plt.subplots(figsize=(10, 3.6))
    ax.axhline(0.0, color='black')
    for t, name, direction, text_x in events:
        ax.annotate(name, (t, 0.0), xytext=(text_x, 0.9 * direction), ha='center',
                    va='bottom' if direction > 0 else 'top', fontsize=8,
                    arrowprops={'arrowstyle': '-', 'color': 'gray', 'linewidth': 0.8})
        ax.plot(t, 0.0, 'o', color='C0')
    ax.set_xscale('log')
    ax.set_xlim(1e-46, 1e22)
    ax.set_ylim(-2.0, 2.0)
    ax.set_yticks([])
    ax.set_xticks([10.0**k for k in range(-45, 20, 5)])
    ax.set_xlabel('ビッグバンからの時間 [s]')
    for side in ('left', 'right', 'top'):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 第 19 章 分野横断の物理
# ---------------------------------------------------------------------------


def logistic_bifurcation() -> Figure:
    """ロジスティック写像 x_{n+1} = r x_n (1 - x_n) の分岐図."""
    r = np.linspace(2.5, 4.0, 2000)
    x = np.full_like(r, 0.5)
    for _ in range(500):
        x = r * x * (1.0 - x)
    rs: list[FloatArray] = []
    xs: list[FloatArray] = []
    for _ in range(200):
        x = r * x * (1.0 - x)
        rs.append(r.copy())
        xs.append(x.copy())
    fig, ax = plt.subplots(figsize=(7, 4.3))
    ax.plot(np.concatenate(rs), np.concatenate(xs), ',', color='black', alpha=0.25)
    ax.set_xlabel('パラメーター r')
    ax.set_ylabel('十分時間がたった後の x')
    ax.set_title('周期倍分岐を経てカオスに至る')
    ax.set_xlim(2.5, 4.0)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# 生成の手順
# ---------------------------------------------------------------------------

FIGURES: dict[str, Callable[[], Figure]] = {
    'pendulum_period': pendulum_period,
    'length_scale': length_scale,
    'theory_map': theory_map,
    'cgh_cube': cgh_cube,
    'standing_wave': standing_wave,
    'fourier_square': fourier_square,
    'pipe_flow': pipe_flow,
    'carnot_cycle': carnot_cycle,
    'em_spectrum': em_spectrum,
    'refraction': refraction,
    'spacetime_diagram': spacetime_diagram,
    'blackbody': blackbody,
    'maxwell_3d': maxwell_3d,
    'quantum_statistics': quantum_statistics,
    'hydrogen_levels': hydrogen_levels,
    'band_schematic': band_schematic,
    'binding_energy': binding_energy,
    'cosmic_history': cosmic_history,
    'logistic_bifurcation': logistic_bifurcation,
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
