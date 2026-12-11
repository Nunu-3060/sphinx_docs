"""平均への回帰.

目的:
    1 回目のテストの成績が悪かった人を選ぶと、何もしなくても
    2 回目の平均点が上がる (平均への回帰) ことを確かめる。
方法:
    1000 人の真の実力を正規分布 (平均 50、標準偏差 10) で与え、
    2 回のテストの点数をそれぞれ「実力 + 独立な測定誤差 (標準偏差 10)」として作る。
    1 回目の下位 10 % を選び、その人たちの 1 回目と 2 回目の平均点を比べる。
実行方法:
    python regression_to_mean.py           # グラフをウィンドウに表示する
    python regression_to_mean.py --save    # regression_to_mean.png に保存する
関連する章:
    第 4 章 測定・誤差・統計、第 26 章 科学と疑似科学
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]
BoolArray = npt.NDArray[np.bool_]

N_PEOPLE = 1000
ABILITY_MEAN = 50.0
ABILITY_STD = 10.0  # 真の実力のばらつき
ERROR_STD = 10.0  # 1 回のテストの測定誤差 (体調や運など)
SEED = 5


def make_scores(rng: np.random.Generator) -> tuple[FloatArray, FloatArray]:
    """全員の 1 回目と 2 回目のテストの点数を返す (2 回の間に介入はない)."""
    ability = rng.normal(ABILITY_MEAN, ABILITY_STD, N_PEOPLE)
    first = ability + rng.normal(0.0, ERROR_STD, N_PEOPLE)
    second = ability + rng.normal(0.0, ERROR_STD, N_PEOPLE)
    return first, second


def select_lowest(scores: FloatArray, fraction: float = 0.1) -> BoolArray:
    """点数が下位 fraction の割合に入る人を True とする配列を返す."""
    threshold = np.quantile(scores, fraction)
    selected: BoolArray = scores <= threshold
    return selected


def main() -> None:
    parser = argparse.ArgumentParser(description='平均への回帰')
    parser.add_argument('--save', action='store_true', help='regression_to_mean.png に保存する')
    args = parser.parse_args()

    first, second = make_scores(np.random.default_rng(SEED))
    lowest = select_lowest(first)
    mean_first = float(first[lowest].mean())
    mean_second = float(second[lowest].mean())
    print(f'selected: {lowest.sum()} people (bottom 10 % in test 1)')
    print(f'mean score of selected: test 1 = {mean_first:.1f}, test 2 = {mean_second:.1f}')
    print(f'mean score of all     : test 1 = {first.mean():.1f}, test 2 = {second.mean():.1f}')

    fig, (ax_scatter, ax_bar) = plt.subplots(1, 2, figsize=(10, 4.5),
                                             gridspec_kw={'width_ratios': [3, 2]})
    ax_scatter.scatter(first[~lowest], second[~lowest], s=6, color='lightgray', label='others')
    ax_scatter.scatter(first[lowest], second[lowest], s=10, color='tab:red', label='bottom 10 % in test 1')
    lims = [0.0, 100.0]
    ax_scatter.plot(lims, lims, 'k--', linewidth=1, label='test 2 = test 1')
    ax_scatter.set_xlim(lims)
    ax_scatter.set_ylim(lims)
    ax_scatter.set_aspect('equal')
    ax_scatter.set_xlabel('test 1 score')
    ax_scatter.set_ylabel('test 2 score')
    ax_scatter.set_title(f'Scores of {N_PEOPLE} people')
    ax_scatter.legend(fontsize='small', loc='upper left')

    bars = ax_bar.bar(['test 1', 'test 2'], [mean_first, mean_second], color=['tab:red', 'tab:orange'])
    ax_bar.bar_label(bars, fmt='%.1f')
    ax_bar.axhline(ABILITY_MEAN, color='black', linestyle='--', linewidth=1, label='population mean')
    ax_bar.set_ylim(0.0, 70.0)
    ax_bar.set_ylabel('mean score of the selected group')
    ax_bar.set_title('No intervention between tests')
    ax_bar.legend(fontsize='small', loc='upper left')
    fig.tight_layout()

    if args.save:
        fig.savefig('regression_to_mean.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
