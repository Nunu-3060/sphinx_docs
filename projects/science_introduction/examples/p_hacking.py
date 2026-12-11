"""多重比較による偽陽性 (p ハッキング).

目的:
    本当は差がない 2 群でも、多くの指標を調べて「どれか 1 つでも有意なら報告する」と、
    偽陽性 (誤って「差がある」と結論すること) の割合が大きくなることを確かめる。
方法:
    各群 30 人の 2 群に、同じ正規分布から k 個の指標の値を乱数で与える。
    指標ごとに t 検定 (scipy.stats.ttest_ind) を行い、どれか 1 つでも p < 0.05 なら「有意」とする。
    この研究を多数回くり返して偽陽性率を求め、理論値 1 - 0.95^k と比べる。
実行方法:
    python p_hacking.py           # グラフをウィンドウに表示する
    python p_hacking.py --save    # p_hacking.png に保存する
関連する章:
    第 4 章 測定・誤差・統計、第 5 章 科学の営み
"""

import argparse

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
from scipy import stats

FloatArray = npt.NDArray[np.float64]
BoolArray = npt.NDArray[np.bool_]

ALPHA = 0.05  # 有意水準
GROUP_SIZE = 30  # 1 群の人数
N_STUDIES = 3000  # k ごとに模擬する研究の数
SEED = 3


def simulate_study(rng: np.random.Generator, n_metrics: int, n_studies: int) -> BoolArray:
    """差がない 2 群を n_metrics 個の指標で比べる研究を n_studies 回模擬する.

    研究ごとに、どれか 1 つの指標でも p < ALPHA なら True (「有意」と報告) を返す。
    """
    shape = (n_studies, GROUP_SIZE, n_metrics)
    group_a = rng.normal(0.0, 1.0, shape)
    group_b = rng.normal(0.0, 1.0, shape)  # 母集団は group_a と同じ (本当は差がない)
    p_values = stats.ttest_ind(group_a, group_b, axis=1).pvalue
    significant: BoolArray = np.any(p_values < ALPHA, axis=1)
    return significant


def false_positive_rate(rng: np.random.Generator, n_metrics: int, n_studies: int = N_STUDIES) -> float:
    """「有意」と報告された研究の割合 (偽陽性率) を返す."""
    return float(np.mean(simulate_study(rng, n_metrics, n_studies)))


def main() -> None:
    parser = argparse.ArgumentParser(description='多重比較による偽陽性')
    parser.add_argument('--save', action='store_true', help='p_hacking.png に保存する')
    args = parser.parse_args()

    rng = np.random.default_rng(SEED)
    ks = np.arange(1, 21)
    simulated = np.array([false_positive_rate(rng, int(k)) for k in ks])
    theory = 1.0 - (1.0 - ALPHA) ** ks
    for k, sim, th in zip(ks, simulated, theory):
        print(f'k = {k:2d}: simulated = {sim:.3f}, theory = {th:.3f}')

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.plot(ks, theory, '-', color='gray', label='theory: 1 - 0.95^k')
    ax.plot(ks, simulated, 'o', color='tab:red', label=f'simulation ({N_STUDIES} studies each)')
    ax.axhline(ALPHA, color='black', linestyle='--', linewidth=1, label='nominal 0.05')
    ax.set_xlabel('number of outcome measures tested, k')
    ax.set_ylabel('false positive rate')
    ax.set_title('Chance of at least one p < 0.05 when there is no real effect')
    ax.set_xticks(ks)
    ax.set_ylim(0.0, 0.7)
    ax.legend()
    ax.grid(True)
    fig.tight_layout()

    if args.save:
        fig.savefig('p_hacking.png', dpi=100)
    else:
        plt.show()


if __name__ == '__main__':
    main()
