"""Gray-Scott モデルを計算し、画像や動画を出力する。

使い方の例:

    python gray_scott.py --feed 0.0367 --kill 0.0649 --steps 10000 --png out/mitosis.png
    python gray_scott.py --feed 0.054 --kill 0.062 --steps 12000 --mp4 out/coral.mp4

格子の間隔 dx = 1、時間の刻み dt = 1、拡散係数 du = 0.2・dv = 0.1 とする。
この値は Pearson (1993) の設定（du = 2×10⁻⁵、dv = 10⁻⁵、一辺 2.5 を 256 分割）と
ほぼ同じ比率になっている。
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from pathlib import Path
from typing import Literal

import numpy as np

from laplacian import FloatArray, laplacian_2d
from models import GrayScott
from render import VideoWriter, save_image, to_rgb, upscale

Parameter = float | FloatArray


def step(u: FloatArray, v: FloatArray, feed: Parameter, kill: Parameter,
         du: float = 0.2, dv: float = 0.1, dt: float = 1.0) -> None:
    """陽的オイラー法で 1 ステップ進める（u と v を書き換える）。

    feed と kill には配列も渡せる。場所ごとにパラメータを変えるときに使う。
    """
    uvv = u * v * v
    u += dt * (du * laplacian_2d(u, 1.0) - uvv + feed * (1.0 - u))
    v += dt * (dv * laplacian_2d(v, 1.0) + uvv - (feed + kill) * v)


def initial_state(shape: tuple[int, ...], kind: Literal["center", "random"] = "center",
                  seed: int = 0, noise: float = 0.02) -> tuple[FloatArray, FloatArray]:
    """初期状態を作る。

    u = 1、v = 0 の一様な状態（反応が起こらない状態）に、v の「種」を置く。

    * center: 中央に 1 つの正方形
    * random: ランダムな位置に小さな正方形を 20 個
    """
    rng = np.random.default_rng(seed)
    u = np.ones(shape, dtype=np.float32)
    v = np.zeros(shape, dtype=np.float32)
    ny, nx = shape[-2], shape[-1]
    if kind == "center":
        half = max(ny, nx) // 12
        sy = slice(ny // 2 - half, ny // 2 + half)
        sx = slice(nx // 2 - half, nx // 2 + half)
        u[..., sy, sx] = 0.5
        v[..., sy, sx] = 0.25
    else:
        size = max(ny, nx) // 24
        for _ in range(20):
            y = int(rng.integers(0, ny - size))
            x = int(rng.integers(0, nx - size))
            u[..., y:y + size, x:x + size] = 0.5
            v[..., y:y + size, x:x + size] = 0.25
    u += (noise * rng.random(shape)).astype(np.float32)
    v += (noise * rng.random(shape)).astype(np.float32)
    return u, v


def simulate(model: GrayScott, u: FloatArray, v: FloatArray, steps: int, every: int = 0,
             callback: Callable[[int, FloatArray, FloatArray], None] | None = None) -> tuple[FloatArray, FloatArray]:
    """steps ステップ計算する。every > 0 なら every ステップごとに callback を呼ぶ。"""
    u = u.copy()
    v = v.copy()
    for i in range(steps + 1):
        if callback is not None and every > 0 and i % every == 0:
            callback(i, u, v)
        if i < steps:
            step(u, v, model.feed, model.kill, model.du, model.dv)
    return u, v


def main() -> None:
    parser = argparse.ArgumentParser(description="Gray-Scott モデルの計算")
    parser.add_argument("--feed", type=float, default=0.0367, help="供給率 F")
    parser.add_argument("--kill", type=float, default=0.0649, help="除去率 k")
    parser.add_argument("--size", type=int, default=256, help="格子の一辺の点数")
    parser.add_argument("--steps", type=int, default=10000, help="計算するステップ数")
    parser.add_argument("--init", choices=["center", "random"], default="center", help="初期状態")
    parser.add_argument("--seed", type=int, default=0, help="乱数の種")
    parser.add_argument("--png", type=Path, default=Path("out/gray_scott.png"), help="最後の状態を保存する PNG")
    parser.add_argument("--mp4", type=Path, default=None, help="時間発展を保存する MP4（省略すると作らない）")
    parser.add_argument("--every", type=int, default=50, help="動画の 1 コマあたりのステップ数")
    args = parser.parse_args()

    model = GrayScott(feed=args.feed, kill=args.kill)
    u, v = initial_state((args.size, args.size), args.init, args.seed)
    scale = max(1, 512 // args.size)
    if args.mp4 is None:
        u, v = simulate(model, u, v, args.steps)
    else:
        side = args.size * scale
        with VideoWriter(args.mp4, side, side) as video:
            def record(_step: int, _u: FloatArray, current: FloatArray) -> None:
                video.write(upscale(to_rgb(current, "magma", 0.0, 0.4), scale))

            u, v = simulate(model, u, v, args.steps, args.every, record)
        print(f"動画を保存した: {args.mp4}")
    save_image(args.png, v, "magma", 0.0, 0.4, scale)
    print(f"画像を保存した: {args.png}")


if __name__ == "__main__":
    main()
