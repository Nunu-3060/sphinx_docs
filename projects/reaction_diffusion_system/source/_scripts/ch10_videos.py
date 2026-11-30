"""10 章（Gray-Scott モデル）の動画を作る。"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

from common import log, output_dir
from gray_scott import initial_state, simulate
from laplacian import FloatArray
from models import GrayScott
from render import VideoWriter, to_rgb, upscale

OUT = output_dir(__file__)
VIDEOS = (
    ("gs_mitosis", 0.0367, 0.0649, 12000, "center"),
    ("gs_coral", 0.054, 0.062, 12000, "center"),
    ("gs_waves", 0.010, 0.047, 12000, "random"),
)


def make_video(name: str, feed: float, kill: float, steps: int, kind: str) -> str:
    n = 256
    scale = 2
    u, v = initial_state((n, n), "center" if kind == "center" else "random", seed=0)
    with VideoWriter(OUT / f"{name}.mp4", n * scale, n * scale, fps=30, crf=30) as video:
        def record(_step: int, _u: FloatArray, current: FloatArray) -> None:
            video.write(upscale(to_rgb(current, "magma", 0.0, 0.4), scale))

        simulate(GrayScott(feed, kill), u, v, steps, every=steps // 300, callback=record)
    return name


if __name__ == "__main__":
    with ProcessPoolExecutor(max_workers=len(VIDEOS)) as executor:
        for done in executor.map(make_video, *zip(*VIDEOS)):
            log(f"{done}.mp4 を作った")
