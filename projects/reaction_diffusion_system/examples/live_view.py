"""Gray-Scott モデルの計算の様子を、matplotlib のウィンドウにその場で表示する。

* マウスでクリックした場所に v の種を置く。
* キーボードの 1〜5 でパラメータを切り替える。r で初期状態に戻す。

    python live_view.py
"""

from __future__ import annotations

from typing import Any

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from matplotlib.backend_bases import Event, KeyEvent, MouseEvent

from gray_scott import initial_state, step

PRESETS: dict[str, tuple[str, float, float]] = {
    "1": ("分裂する斑点", 0.0367, 0.0649),
    "2": ("珊瑚状", 0.054, 0.062),
    "3": ("迷路", 0.030, 0.057),
    "4": ("斑点", 0.030, 0.062),
    "5": ("波", 0.010, 0.047),
}
SIZE = 200
STEPS_PER_FRAME = 20


class LiveView:
    def __init__(self) -> None:
        self.name, self.feed, self.kill = PRESETS["1"]
        self.u, self.v = initial_state((SIZE, SIZE))
        self.fig, self.ax = plt.subplots(figsize=(6, 6))
        self.image = self.ax.imshow(self.v, cmap="magma", vmin=0.0, vmax=0.4, interpolation="bilinear")
        self.ax.set_axis_off()
        self.update_title()
        self.fig.canvas.mpl_connect("button_press_event", self.on_click)
        self.fig.canvas.mpl_connect("key_press_event", self.on_key)

    def update_title(self) -> None:
        self.ax.set_title(f"{self.name}  F = {self.feed}, k = {self.kill}（1〜5: 切り替え、r: リセット）")

    def on_click(self, event: Event) -> None:
        if not isinstance(event, MouseEvent) or event.inaxes is not self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return
        x, y = int(event.xdata), int(event.ydata)
        r = 4
        self.u[max(0, y - r):y + r, max(0, x - r):x + r] = 0.5
        self.v[max(0, y - r):y + r, max(0, x - r):x + r] = 0.25

    def on_key(self, event: Event) -> None:
        if not isinstance(event, KeyEvent) or event.key is None:
            return
        if event.key in PRESETS:
            self.name, self.feed, self.kill = PRESETS[event.key]
            self.update_title()
        elif event.key == "r":
            self.u, self.v = initial_state((SIZE, SIZE))

    def update(self, _frame: int) -> tuple[Any, ...]:
        for _ in range(STEPS_PER_FRAME):
            step(self.u, self.v, self.feed, self.kill)
        self.image.set_data(self.v)
        return (self.image,)


if __name__ == "__main__":
    plt.rcParams["font.family"] = ["Meiryo", "Yu Gothic", "sans-serif"]
    view = LiveView()
    animation = FuncAnimation(view.fig, view.update, interval=1, blit=False, cache_frame_data=False)
    plt.show()
