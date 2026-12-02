"""3 章: 漸化式 I_n = 1 - n I_{n-1} の前向きの計算の誤差の増大の図."""

from __future__ import annotations

import math

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from recurrence_stability import forward_recurrence, reference_values  # examples/ch03_conditioning

import fig_common


def create_figure() -> Figure:
    """前向きの漸化式の誤差と n! u を片対数で描く."""
    n_max = 20
    n = np.arange(n_max + 1)
    error = np.abs(forward_recurrence(n_max) - reference_values(n_max))
    u = float(np.finfo(float).eps) / 2
    fig, ax = plt.subplots()
    ax.semilogy(n, np.maximum(error, 1e-18), "o-", color=fig_common.BLUE, label="前向きの漸化式の誤差")
    ax.semilogy(n, [math.factorial(int(k)) * u for k in n], "--", color=fig_common.GRAY, label=r"$n!\, u$")
    ax.set_xlabel("n")
    ax.set_ylabel(r"$I_n$ の誤差")
    ax.set_xticks(range(0, n_max + 1, 2))
    ax.set_title(r"$I_n = 1 - n I_{n-1}$ を前向きに計算したときの誤差")
    ax.legend()
    return fig
