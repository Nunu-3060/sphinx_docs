"""本文用の図に共通する設定."""

import matplotlib.pyplot as plt
from matplotlib import font_manager

JAPANESE_FONTS = ['Yu Gothic', 'Meiryo', 'MS Gothic', 'Noto Sans CJK JP', 'IPAexGothic']


def select_fonts() -> list[str]:
    """インストールされている日本語フォントだけを選ぶ (無ければ既定のフォントを使う)."""
    installed = {font.name for font in font_manager.fontManager.ttflist}
    return [name for name in JAPANESE_FONTS if name in installed] + ['sans-serif']


plt.rcParams['font.family'] = select_fonts()
plt.rcParams['axes.unicode_minus'] = False
plt.rcParams['mathtext.fontset'] = 'cm'
