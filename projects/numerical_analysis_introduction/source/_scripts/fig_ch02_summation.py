"""2 章: 総和の方法による誤差の違いの図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from kahan_sum import kahan_sum, naive_sum  # examples/ch02_floating_point/kahan_sum.py
from matplotlib.figure import Figure

import fig_common

FLOOR = 1e-18  # 誤差 0 を両対数グラフに描くための下限


def create_figure() -> Figure:
    """0.1 を n 回足したときの相対誤差を、項数 n に対して描く."""
    u = float(np.finfo(float).eps) / 2
    ns = np.unique(np.geomspace(10, 1_000_000, 25).astype(int))
    names = ["単純な総和", "カハンの総和", "np.sum（ペアごとの総和）"]
    results: dict[str, list[float]] = {name: [] for name in names}
    for n in ns:
        x = [0.1] * int(n)
        exact = math.fsum(x)  # 格納された 0.1 を n 個足した和を正しく丸めた値
        for name, value in zip(names, [naive_sum(x), kahan_sum(x), float(np.sum(x))]):
            results[name].append(max(abs(value - exact) / exact, FLOOR))
    fig, ax = plt.subplots()
    for (name, errs), marker in zip(results.items(), ["o", "s", "^"]):
        ax.loglog(ns, errs, marker=marker, markersize=4, linestyle="-", linewidth=0.8, label=name)
    ax.loglog(ns, ns * u, "--", color=fig_common.GRAY, linewidth=1.0, label=r"$n u$")
    ax.set_xlabel("項数 n")
    ax.set_ylabel("相対誤差")
    ax.set_ylim(FLOOR / 2, 1e-9)
    ax.set_title("0.1 を n 回足したときの相対誤差（誤差 0 は下端に表示）")
    ax.legend()
    return fig
