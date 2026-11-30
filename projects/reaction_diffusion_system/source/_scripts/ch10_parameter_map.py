"""10 章の (F, k) パラメータマップを作る（計算に時間がかかるので独立したスクリプトにしている）。"""

from __future__ import annotations

from common import log, output_dir
from parameter_map import compute_map, plot_map

OUT = output_dir(__file__)

if __name__ == "__main__":
    plot_map(compute_map(ny=256, nx=256, steps=15000), OUT / "parameter_map.png")
    log("10 章のパラメータマップを作った")
