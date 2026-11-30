"""濃度の配列を画像・動画として保存する。

* to_rgb: 2 次元の配列をカラーマップで RGB の画像（uint8）に変換する。
* save_image: 配列を PNG として保存する。
* VideoWriter: ffmpeg を呼び出して、RGB の画像を MP4（H.264）に書き出す。
"""

from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from types import TracebackType
from typing import IO, Any

import numpy as np
import numpy.typing as npt
from matplotlib import colormaps
from PIL import Image

from laplacian import FloatArray

RgbImage = npt.NDArray[np.uint8]


def to_rgb(field: FloatArray, cmap: str = "viridis", vmin: float | None = None, vmax: float | None = None) -> RgbImage:
    """配列を [vmin, vmax] の範囲で正規化し、カラーマップで色を付ける。"""
    lo = float(np.min(field)) if vmin is None else vmin
    hi = float(np.max(field)) if vmax is None else vmax
    normalized = np.clip((field - lo) / max(hi - lo, 1e-12), 0.0, 1.0)
    rgba: npt.NDArray[np.floating[Any]] = colormaps[cmap](normalized)
    rgb: RgbImage = (rgba[..., :3] * 255.0 + 0.5).astype(np.uint8)
    return rgb


def upscale(image: RgbImage, factor: int) -> RgbImage:
    """画素を factor 倍に引き伸ばす（ぼかさずに拡大する）。"""
    if factor == 1:
        return image
    enlarged: RgbImage = np.repeat(np.repeat(image, factor, axis=0), factor, axis=1)
    return enlarged


def save_image(path: Path, field: FloatArray, cmap: str = "viridis", vmin: float | None = None,
               vmax: float | None = None, scale: int = 1) -> None:
    """配列を PNG として保存する。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(upscale(to_rgb(field, cmap, vmin, vmax), scale)).save(path, optimize=True)


class VideoWriter:
    """ffmpeg の標準入力に画像を送り、MP4 を作る。

    with VideoWriter(path, width, height) as video:
        video.write(rgb_image)

    crf は画質の指定で、大きいほどファイルが小さくなる（画質は下がる）。
    """

    def __init__(self, path: Path, width: int, height: int, fps: int = 30, crf: int = 28) -> None:
        if shutil.which("ffmpeg") is None:
            raise RuntimeError("ffmpeg が見つからない。PATH を確認すること。")
        if width % 2 or height % 2:
            raise ValueError("H.264 では幅と高さを偶数にする必要がある")
        path.parent.mkdir(parents=True, exist_ok=True)
        self.size = (height, width)
        command = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", str(fps), "-i", "-",
            "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", str(path),
        ]
        self.process = subprocess.Popen(command, stdin=subprocess.PIPE)

    def write(self, image: RgbImage) -> None:
        if image.shape[:2] != self.size:
            raise ValueError(f"画像の大きさ {image.shape[:2]} が動画の大きさ {self.size} と異なる")
        stdin: IO[bytes] | None = self.process.stdin
        assert stdin is not None
        stdin.write(np.ascontiguousarray(image).tobytes())

    def close(self) -> None:
        if self.process.stdin is not None:
            self.process.stdin.close()
        if self.process.wait() != 0:
            raise RuntimeError("ffmpeg が異常終了した")

    def __enter__(self) -> VideoWriter:
        return self

    def __exit__(self, exc_type: type[BaseException] | None, exc: BaseException | None,
                 traceback: TracebackType | None) -> None:
        self.close()
