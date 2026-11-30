# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import sys
from pathlib import Path

from sphinx.application import Sphinx
from sphinx.errors import ExtensionError

# サンプルの変換スクリプトを読み込めるようにする
_SOURCE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SOURCE_DIR / '_scripts'))

# -- Project information -----------------------------------------------------

project = 'Marp 入門'
copyright = '2026, Nunu_3060'
author = 'Nunu_3060'

version = '1.0'
release = '1.0'

# -- General configuration ---------------------------------------------------

extensions = [
    'sphinx.ext.githubpages',  # .nojekyll を出力する
    'sphinx.ext.graphviz',
]

exclude_patterns = ['_scripts', '_generated/site', 'Thumbs.db', '.DS_Store']

language = 'ja'

numfig = True
numfig_format = {
    'figure': '図 %s',
    'table': '表 %s',
    'code-block': 'リスト %s',
}

# 本文中のコード例は既定で強調表示しない（言語は code-block ごとに指定する）
highlight_language = 'none'

# -- Options for Graphviz ----------------------------------------------------

graphviz_output_format = 'svg'
graphviz_dot_args = [
    '-Gfontname=Meiryo',
    '-Nfontname=Meiryo',
    '-Efontname=Meiryo',
]

# -- Options for HTML output -------------------------------------------------

html_theme = 'sphinx_rtd_theme'
html_title = 'Marp 入門'
html_static_path = ['_static']
html_css_files = ['custom.css']
html_show_sourcelink = False  # 「ソースを表示」リンクを出さない
html_copy_source = False  # _sources に rst をコピーしない

# サンプル一式と変換したスライド（HTML・PDF）を build/html にそのまま置く。
# 中身はビルド開始時に作るが、設定の検査で存在を確かめられるので、ディレクトリだけ先に作っておく
(_SOURCE_DIR / '_generated' / 'site').mkdir(parents=True, exist_ok=True)
html_extra_path = ['_generated/site']

# -- Build examples ----------------------------------------------------------


def _build_examples(app: Sphinx) -> None:
    """HTML のビルド開始時に、examples のスライドを marp-cli で変換する."""
    if app.builder.format != 'html':
        return
    import build_examples
    try:
        count = build_examples.build_all()
    except build_examples.BuildError as exc:
        raise ExtensionError(f'サンプルのスライドを変換できなかった: {exc}') from exc
    print(f'converted: {count} Marp decks')


def setup(app: Sphinx) -> None:
    app.connect('builder-inited', _build_examples)
