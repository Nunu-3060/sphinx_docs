"""サンプルコードに共通する描画の補助.

各サンプルは次のように使う。

    save = parse_save_flag('サンプルの説明')
    fig = ...                      # 図を作る
    show_or_save(fig, __file__, save)

``--save`` を付けて実行すると、カレントディレクトリーに「サンプル名.png」として保存する。
付けなければウィンドウに表示する。
"""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.figure import Figure

JAPANESE_FONTS = ['Yu Gothic', 'Meiryo', 'MS Gothic', 'Noto Sans CJK JP', 'IPAexGothic']


def use_japanese_font() -> None:
    """インストールされている日本語フォントを matplotlib に設定する."""
    installed = {font.name for font in font_manager.fontManager.ttflist}
    plt.rcParams['font.family'] = [name for name in JAPANESE_FONTS if name in installed] + ['sans-serif']
    plt.rcParams['axes.unicode_minus'] = False


def parse_save_flag(description: str) -> bool:
    """コマンドライン引数を解析し、--save が指定されたかを返す."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument('--save', action='store_true', help='図をウィンドウに表示せず PNG ファイルに保存する')
    return bool(parser.parse_args().save)


def show_or_save(fig: Figure, script: str, save: bool) -> None:
    """save が True なら「スクリプト名.png」に保存し、False ならウィンドウに表示する."""
    if save:
        fig.savefig(f'{Path(script).stem}.png', dpi=100)
    else:
        plt.show()


use_japanese_font()
