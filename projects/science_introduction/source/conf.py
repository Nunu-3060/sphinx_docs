# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

import os
import sys
from pathlib import Path

from sphinx.application import Sphinx

# 図の生成スクリプトを読み込めるようにする
_SOURCE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_SOURCE_DIR / '_scripts'))

# -- Project information -----------------------------------------------------

project = '科学入門'
copyright = '2026, Nunu_3060'
author = 'Nunu_3060'

version = '1.0'
release = '1.0'

# -- General configuration ---------------------------------------------------

extensions = [
    'sphinx.ext.githubpages',  # .nojekyll を出力する
    'sphinx.ext.graphviz',
    'sphinx.ext.mathjax',
]

exclude_patterns = ['_scripts', 'Thumbs.db', '.DS_Store']

language = 'ja'

numfig = True
numfig_format = {
    'figure': '図 %s',
    'table': '表 %s',
    'code-block': 'リスト %s',
}

# -- Options for Graphviz ----------------------------------------------------

graphviz_output_format = 'svg'
graphviz_dot_args = [
    '-Gfontname=Meiryo',
    '-Nfontname=Meiryo',
    '-Efontname=Meiryo',
]

# -- Options for HTML output -------------------------------------------------

html_theme = 'sphinx_rtd_theme'
html_theme_options = {
    'navigation_depth': 3,
}
html_static_path = ['_static']
html_css_files = ['custom.css']
html_show_sourcelink = False  # 「ソースを表示」リンクを出さない
html_copy_source = False  # _sources に rst をコピーしない

# -- Options for linkcheck ---------------------------------------------------

linkcheck_ignore = [
    # 自動アクセスに 403 を返す（ブラウザで論文を閲覧できることを確認済み）
    r'https://doi\.org/10\.1126/science\.aac4716',
    r'https://doi\.org/10\.1080/00031305\.2016\.1154108',
    r'https://doi\.org/10\.17226/25303',
]

# DOI は出版社のページへ転送されるのが正常な動作である
linkcheck_allowed_redirects = {
    r'https://doi\.org/.*': r'https://.*',
}

# -- Figure generation -------------------------------------------------------


def _generate_figures(app: Sphinx) -> None:
    """HTML のビルド開始時に、本文で使う図を images に生成する."""
    if app.builder.format != 'html' or os.environ.get('SCIENCE_SKIP_FIGURES'):
        return
    import generate_figures
    generate_figures.main(_SOURCE_DIR / 'images')


def _remove_empty_sources(app: Sphinx, exception: Exception | None) -> None:
    """html_copy_source = False でも作られる空の _sources フォルダーを削除する."""
    sources = Path(app.outdir) / '_sources'
    if exception is None and sources.is_dir() and not any(sources.iterdir()):
        sources.rmdir()


def setup(app: Sphinx) -> None:
    app.connect('builder-inited', _generate_figures)
    app.connect('build-finished', _remove_empty_sources)
