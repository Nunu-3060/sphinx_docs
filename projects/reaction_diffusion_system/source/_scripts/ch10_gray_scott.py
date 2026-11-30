"""10 章（Gray-Scott モデル）の図を作る。"""

from __future__ import annotations

from typing import Literal

import numpy as np

from common import image_panels, log, output_dir, plt, save
from gray_scott import initial_state, step
from laplacian import FloatArray
from models import GrayScott

OUT = output_dir(__file__)

# 本文で紹介するパラメータ（名前は本書での呼び方）と初期状態
GALLERY: tuple[tuple[str, float, float, Literal["center", "random"]], ...] = (
    ("波", 0.010, 0.047, "random"),
    ("乱れた波", 0.026, 0.051, "random"),
    ("迷路", 0.030, 0.057, "center"),
    ("珊瑚状", 0.054, 0.062, "center"),
    ("虫状", 0.058, 0.065, "center"),
    ("斑点", 0.030, 0.062, "center"),
    ("分裂する斑点", 0.0367, 0.0649, "center"),
    ("穴", 0.039, 0.058, "center"),
)


def uniform_states() -> None:
    """k = 0.06 のときの一様な定常状態と、その安定性。"""
    k = 0.06
    feeds = np.linspace(0.001, 0.1, 2000)
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    ax.plot(feeds, np.ones_like(feeds), "k-", lw=1.5, label="(u, v) = (1, 0)（常に安定）")
    branches: dict[str, list[tuple[float, float, bool]]] = {"upper": [], "lower": []}
    for f in feeds:
        model = GrayScott(float(f), k)
        states = model.homogeneous_states()
        if len(states) < 3:
            continue
        for name, (u, v) in zip(("upper", "lower"), states[1:]):
            eig = np.linalg.eigvals(model.jacobian(u, v))
            branches[name].append((float(f), u, bool(np.all(eig.real < 0))))
    for name, color in (("upper", "tab:blue"), ("lower", "tab:red")):
        data = np.array(branches[name])
        stable = data[:, 2] > 0.5
        ax.plot(data[stable, 0], data[stable, 1], "-", color=color, lw=1.5)
        ax.plot(data[~stable, 0], data[~stable, 1], ":", color=color, lw=1.5)
    ax.plot([], [], "-", color="0.4", label="安定（実線）")
    ax.plot([], [], ":", color="0.4", label="不安定（点線）")
    ax.set_xlabel("F")
    ax.set_ylabel("一様な定常状態の u")
    ax.set_title("k = 0.06", fontsize=10)
    ax.legend(fontsize=8, loc="lower right")
    save(fig, OUT / "uniform_states.png")


def gallery() -> None:
    """8 種類のパラメータで計算したパターン（v）。初期状態ごとに 1 つの配列にまとめて計算する。"""
    n = 128
    results: dict[str, FloatArray] = {}
    for kind in ("center", "random"):
        entries = [entry for entry in GALLERY if entry[3] == kind]
        feed = np.array([f for _, f, _, _ in entries], np.float32)[:, None, None]
        kill = np.array([k for _, _, k, _ in entries], np.float32)[:, None, None]
        u, v = initial_state((len(entries), n, n), kind, seed=0)
        for _ in range(15000):
            step(u, v, feed, kill)
        for entry, field in zip(entries, v):
            results[entry[0]] = field
    titles = [f"{name}\nF = {f}, k = {k}" for name, f, k, _ in GALLERY]
    fields = [results[name] for name, _, _, _ in GALLERY]
    image_panels(fields, titles, OUT / "gallery.png", cmap="magma", columns=4, vmin=0.0, vmax=0.4, size=2.4)


def mitosis_steps() -> None:
    """1 つの斑点が分裂を繰り返す様子。"""
    n = 128
    u, v = initial_state((n, n), "center", seed=0, noise=0.0)
    model = GrayScott(0.0367, 0.0649)
    fields: list[FloatArray] = []
    titles = []
    done = 0
    for target in (0, 1000, 2000, 3000, 4500, 7000):
        for _ in range(target - done):
            step(u, v, model.feed, model.kill)
        done = target
        fields.append(v.copy())
        titles.append(f"{target} ステップ")
    image_panels(fields, titles, OUT / "mitosis_steps.png", cmap="magma", columns=6, vmin=0.0, vmax=0.4, size=1.8)


KINDS: tuple[tuple[Literal["center", "random"], str], ...] = (
    ("center", "中央に 1 つの種"),
    ("random", "ランダムな 20 個の種"),
)


def initial_conditions() -> None:
    """同じパラメータでも、初期状態によって最終的な形が変わる。"""
    n = 128
    fields: list[FloatArray] = []
    titles = []
    for name, f, k in (("珊瑚状", 0.054, 0.062), ("斑点", 0.030, 0.062)):
        for kind, label in KINDS:
            u, v = initial_state((n, n), kind, seed=3)
            for _ in range(10000):
                step(u, v, f, k)
            fields.append(v)
            titles.append(f"{name}：{label}")
    image_panels(fields, titles, OUT / "initial_conditions.png", cmap="magma", columns=4, vmin=0.0, vmax=0.4,
                 size=2.4)


if __name__ == "__main__":
    uniform_states()
    mitosis_steps()
    initial_conditions()
    gallery()
    log("10 章の図を作った")
