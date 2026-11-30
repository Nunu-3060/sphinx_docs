"""興奮系の Barkley モデルで螺旋波を作る。

    ∂u/∂t = ∇²u + u (1 - u) (u - (v + b) / a) / eps
    ∂v/∂t = h(u) - v

h(u) = u とすれば Barkley モデル、h(u) を区分的な 3 次関数にすれば
Bär と Eiswirth が螺旋波の破断（乱流状態）を調べたモデルになる。

使い方の例:

    python spiral_wave.py --png out/spiral.png
    python spiral_wave.py --variant breakup --eps 0.08 --time 200 --mp4 out/breakup.mp4
"""

from __future__ import annotations

import argparse
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import numpy as np

from laplacian import FloatArray, laplacian_2d
from render import VideoWriter, save_image, to_rgb, upscale

Variant = Literal["barkley", "breakup"]


@dataclass(frozen=True)
class ExcitableMedium:
    """興奮系のパラメータ。"""

    a: float = 0.75
    b: float = 0.06
    eps: float = 0.02
    variant: Variant = "barkley"

    def recovery(self, u: FloatArray) -> FloatArray:
        """回復変数 v の目標値 h(u)。"""
        if self.variant == "barkley":
            return u
        # Bär と Eiswirth のモデル: u が 1/3 を超えるまでは回復変数が増えない。
        cubic = 1.0 - 6.75 * u * (u - 1.0) ** 2
        result: FloatArray = np.where(u < 1.0 / 3.0, 0.0, np.where(u > 1.0, 1.0, cubic)).astype(u.dtype)
        return result

    def step(self, u: FloatArray, v: FloatArray, dt: float, dx: float) -> None:
        """陽的オイラー法で 1 ステップ進める。境界は流れが 0（ノイマン境界）。"""
        threshold = (v + self.b) / self.a
        u += dt * (laplacian_2d(u, dx, "neumann") + u * (1.0 - u) * (u - threshold) / self.eps)
        v += dt * (self.recovery(u) - v)


def broken_wave(n: int, refractory: float) -> tuple[FloatArray, FloatArray]:
    """螺旋波の「種」を作る。

    下半分に縦長の興奮した帯（u = 1）を置き、その左側を不応期（v が大きい状態）にする。
    帯は右にしか進めず、上端が自由端になるので、そこが巻き込んで螺旋になる。
    """
    u = np.zeros((n, n), np.float32)
    v = np.zeros((n, n), np.float32)
    c = n // 2
    u[c:, c - 4:c + 4] = 1.0
    v[c:, c - 14:c - 4] = refractory
    return u, v


def simulate(medium: ExcitableMedium, n: int = 256, dx: float = 0.5, dt: float = 0.02, time: float = 60.0,
             every: int = 0, callback: Callable[[int, FloatArray], None] | None = None) -> FloatArray:
    """螺旋波を計算して最後の u を返す。every > 0 なら every ステップごとに callback を呼ぶ。"""
    refractory = medium.a / 2.0 if medium.variant == "barkley" else 0.8
    u, v = broken_wave(n, refractory)
    steps = int(round(time / dt))
    for i in range(steps + 1):
        if callback is not None and every > 0 and i % every == 0:
            callback(i, u)
        if i < steps:
            medium.step(u, v, dt, dx)
    return u


def main() -> None:
    parser = argparse.ArgumentParser(description="螺旋波の計算")
    parser.add_argument("--variant", choices=["barkley", "breakup"], default="barkley", help="モデルの種類")
    parser.add_argument("--eps", type=float, default=None, help="時間スケールの比 eps")
    parser.add_argument("--time", type=float, default=60.0, help="計算する時間")
    parser.add_argument("--size", type=int, default=256, help="格子の一辺の点数")
    parser.add_argument("--png", type=Path, default=Path("out/spiral.png"), help="最後の状態を保存する PNG")
    parser.add_argument("--mp4", type=Path, default=None, help="時間発展を保存する MP4")
    args = parser.parse_args()

    if args.variant == "barkley":
        medium = ExcitableMedium(eps=args.eps or 0.02)
    else:
        medium = ExcitableMedium(a=0.84, b=0.07, eps=args.eps or 0.08, variant="breakup")
    scale = max(1, 512 // args.size)
    if args.mp4 is None:
        u = simulate(medium, args.size, time=args.time)
    else:
        side = args.size * scale
        with VideoWriter(args.mp4, side, side) as video:
            def record(_step: int, current: FloatArray) -> None:
                video.write(upscale(to_rgb(current, "inferno", 0.0, 1.0), scale))

            u = simulate(medium, args.size, time=args.time, every=25, callback=record)
        print(f"動画を保存した: {args.mp4}")
    save_image(args.png, u, "inferno", 0.0, 1.0, scale)
    print(f"画像を保存した: {args.png}")


if __name__ == "__main__":
    main()
