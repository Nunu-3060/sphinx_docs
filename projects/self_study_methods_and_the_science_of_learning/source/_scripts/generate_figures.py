"""本文で使う図を生成する.

Sphinx のビルド開始時に conf.py から main() が呼び出される。
単独で実行してもよい（python generate_figures.py）。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from matplotlib.figure import Figure

OUT_DIR = Path(__file__).resolve().parent.parent / "images"

plt.switch_backend("Agg")  # 画面に表示せず、ファイルにだけ描画する
plt.rcParams["font.family"] = ["Meiryo", "Yu Gothic", "sans-serif"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3

COLORS = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e"]

FloatArray = npt.NDArray[np.float64]


def save(fig: Figure, name: str) -> None:
    """図を PNG で保存して閉じる."""
    fig.tight_layout()
    fig.savefig(OUT_DIR / f"{name}.png", dpi=110)
    plt.close(fig)


def fig_ebbinghaus() -> None:
    """Ebbinghaus（1885）の節約率の実測値."""
    hours = np.array([20.0 / 60.0, 1.0, 8.8, 24.0, 48.0, 6.0 * 24.0, 31.0 * 24.0])
    savings = np.array([58.2, 44.2, 35.8, 33.7, 27.8, 25.4, 21.1])
    labels = ["20 分", "1 時間", "8.8 時間", "1 日", "2 日", "6 日", "31 日"]

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(hours, savings, marker="o", color=COLORS[0])
    for x, y, label in zip(hours, savings, labels):
        ax.annotate(f"{label}\n{y:.1f} %", (x, y), textcoords="offset points", xytext=(0, 8),
                    ha="center", fontsize=8)
    ax.set_xscale("log")
    ax.set_xlabel("学習してからの経過時間 [時間]（対数目盛）")
    ax.set_ylabel("節約率 [%]")
    ax.set_ylim(0, 75)
    ax.set_title("Ebbinghaus（1885）の実験結果：再学習での節約率")
    save(fig, "ebbinghaus_savings")


def retention_curve(t: FloatArray, review_days: list[float], s0: float, growth: float) -> FloatArray:
    """復習のたびに記憶の安定性が growth 倍になるモデルで、保持率を計算する.

    保持率は R = exp(-(t - t_last) / S) とし、復習した時点で R を 1 に戻す。
    """
    r = np.empty_like(t)
    stability = s0
    last = 0.0
    reviews = sorted(review_days)
    k = 0
    for i, ti in enumerate(t):
        while k < len(reviews) and ti >= reviews[k]:
            last = reviews[k]
            stability *= growth
            k += 1
        r[i] = np.exp(-(ti - last) / stability)
    return r


def fig_retention_reviews() -> None:
    """復習の有無による保持率の変化（モデルによる概念図）."""
    t = np.linspace(0.0, 30.0, 3001)
    no_review = retention_curve(t, [], s0=1.5, growth=2.5)
    reviews = [1.0, 3.0, 7.0, 16.0]
    with_review = retention_curve(t, reviews, s0=1.5, growth=2.5)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.plot(t, no_review * 100, color=COLORS[1], label="復習なし")
    ax.plot(t, with_review * 100, color=COLORS[0], label="間隔を広げながら復習")
    for d in reviews:
        ax.axvline(d, color="gray", linestyle=":", linewidth=1)
    ax.set_xlabel("学習してからの日数")
    ax.set_ylabel("思い出せる確率 [%]")
    ax.set_ylim(0, 105)
    ax.set_title("復習による保持率の変化（モデルによる概念図）")
    ax.legend(loc="center right")
    save(fig, "retention_reviews")


def fig_massed_spaced() -> None:
    """集中学習と分散学習の成績（説明用の架空の値）."""
    timing = ["学習の直後", "1 週間後"]
    massed = [80, 35]
    spaced = [70, 55]
    x = np.arange(len(timing))
    width = 0.35

    fig, ax = plt.subplots(figsize=(6, 4))
    ax.bar(x - width / 2, massed, width, label="集中学習（一度にまとめて）", color=COLORS[1])
    ax.bar(x + width / 2, spaced, width, label="分散学習（間隔を空けて）", color=COLORS[0])
    ax.set_xticks(x, timing)
    ax.set_ylabel("テストの成績 [%]")
    ax.set_ylim(0, 100)
    ax.set_title("集中学習と分散学習（数値は説明用の架空の値）")
    ax.legend(loc="upper right")
    save(fig, "massed_spaced")


def sm2_intervals(ef: float, count: int) -> list[float]:
    """SM-2 の復習間隔（日）を、毎回同じ評価だった場合について計算する."""
    intervals: list[float] = []
    for n in range(1, count + 1):
        if n == 1:
            intervals.append(1.0)
        elif n == 2:
            intervals.append(6.0)
        else:
            intervals.append(intervals[-1] * ef)
    return intervals


def fig_sm2_intervals() -> None:
    """易しさ係数 EF による復習間隔の違い."""
    count = 7
    fig, ax = plt.subplots(figsize=(7, 4))
    for ef, color in zip([1.3, 1.8, 2.5], COLORS):
        days = np.cumsum(sm2_intervals(ef, count))
        ax.plot(range(1, count + 1), days, marker="o", color=color, label=f"EF = {ef}")
    ax.set_xlabel("復習の回数")
    ax.set_ylabel("最初の学習からの日数")
    ax.set_title("SM-2 の復習日（毎回同じ評価だった場合）")
    ax.legend(loc="upper left")
    save(fig, "sm2_intervals")


def fig_effect_size() -> None:
    """効果量 d と 2 つの群の分布の重なり."""
    x = np.linspace(-4.0, 5.0, 900)

    def normal_pdf(mu: float) -> FloatArray:
        density: FloatArray = np.exp(-0.5 * (x - mu) ** 2) / np.sqrt(2.0 * np.pi)
        return density

    fig, axes = plt.subplots(1, 3, figsize=(9, 3), sharey=True)
    for ax, d in zip(axes, [0.2, 0.5, 0.8]):
        ax.plot(x, normal_pdf(0.0), color=COLORS[1], label="比較群")
        ax.plot(x, normal_pdf(d), color=COLORS[0], label="介入群")
        ax.fill_between(x, np.minimum(normal_pdf(0.0), normal_pdf(d)), color="gray", alpha=0.25)
        ax.set_title(f"d = {d}")
        ax.set_xlabel("成績（標準偏差を単位とする）")
        ax.set_yticks([])
    axes[0].legend(loc="upper left", fontsize=8)
    save(fig, "effect_size")


def main() -> None:
    """すべての図を生成する."""
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig_ebbinghaus()
    fig_retention_reviews()
    fig_massed_spaced()
    fig_sm2_intervals()
    fig_effect_size()
    print(f"generated figures in {OUT_DIR}")


if __name__ == "__main__":
    main()
