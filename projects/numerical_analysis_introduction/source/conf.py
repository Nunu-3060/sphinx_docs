"""Sphinx の設定ファイル（数値解析入門）."""

from __future__ import annotations

import ast
import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

from sphinx.application import Sphinx

project = "数値解析入門"
author = "Nunu_3060"
copyright = "2026, Nunu_3060"
release = "1.0"

language = "ja"

extensions = [
    "sphinx.ext.githubpages",  # .nojekyll を出力する
    "sphinx.ext.graphviz",
    "sphinx.ext.mathjax",
    "sphinx_copybutton",
]

templates_path: list[str] = []
exclude_patterns: list[str] = ["_scripts", "_generated/outputs"]

html_theme = "sphinx_rtd_theme"
html_theme_options = {"navigation_depth": 3}
html_static_path = ["_static", "_generated/videos"]
html_css_files = ["custom.css"]
html_title = project

# 出力された HTML から rst ソースを閲覧できないようにする
html_copy_source = False
html_show_sourcelink = False

# 図・表・コード・数式に章ごとの番号を付け、:numref: と :eq: で参照できるようにする
numfig = True
numfig_secnum_depth = 1
numfig_format = {
    "figure": "図 %s",
    "table": "表 %s",
    "code-block": "リスト %s",
    "section": "%s 節",
}
math_numfig = True
math_eqref_format = "({number})"  # 本文では「式 :eq:`ラベル`」と書く

# MathJax の設定（太字のベクトルなどのマクロ）
mathjax3_config = {
    # \bm で使う boldsymbol 拡張は、自動読み込みに頼らず最初に読み込む
    "loader": {"load": ["[tex]/boldsymbol"]},
    "tex": {
        "packages": {"[+]": ["boldsymbol"]},
        "macros": {
            "bm": ["{\\boldsymbol{#1}}", 1],
            "eps": "{\\varepsilon_{\\mathrm{mach}}}",
            "cond": "{\\operatorname{cond}}",
            "diag": "{\\operatorname{diag}}",
            "sign": "{\\operatorname{sign}}",
        }
    }
}

highlight_language = "python"

# コピーボタンでプロンプト（$ や >>>）をコピー対象から除く
copybutton_prompt_text = r"\$ |>>> |> "
copybutton_prompt_is_regexp = True

# Graphviz の図は拡大しても劣化しない SVG で出力する
graphviz_output_format = "svg"
graphviz_dot_args = ["-Gfontname=Meiryo", "-Nfontname=Meiryo", "-Efontname=Meiryo"]

# dot コマンドが PATH に無い場合は、Windows の既定のインストール先を PATH に加える
if shutil.which("dot") is None:
    _GRAPHVIZ_BIN = Path(os.environ.get("ProgramFiles", r"C:\Program Files"), "Graphviz", "bin")
    if (_GRAPHVIZ_BIN / "dot.exe").exists():
        os.environ["PATH"] = f"{_GRAPHVIZ_BIN}{os.pathsep}{os.environ['PATH']}"

_SOURCE = Path(__file__).resolve().parent
_ROOT = _SOURCE.parent
_EXAMPLES = _ROOT / "examples"
_GENERATED = _SOURCE / "_generated"


def _build_assets() -> None:
    """図・動画・サンプルの実行結果を別プロセスで生成する（失敗したらビルドを止める）."""
    script = _SOURCE / "_scripts" / "build_assets.py"
    result = subprocess.run([sys.executable, str(script)], check=False)
    if result.returncode != 0:
        raise RuntimeError("図・動画・サンプルの実行結果の生成に失敗した。")


def _summary(path: Path) -> str:
    """Python のファイルの docstring の 1 行目を返す."""
    module = ast.parse(path.read_text(encoding="utf-8"))
    doc = ast.get_docstring(module) or ""
    first = doc.strip().splitlines()[0].rstrip("。.") if doc.strip() else ""
    # rst として解釈される記号（|x| の置換参照など）を無効にする
    for char in ("\\", "|", "*", "`", "_"):
        first = first.replace(char, "\\" + char)
    return first


def _folder_caption(folder: Path) -> str:
    """サンプルのフォルダの表題（例: "ch04_nonlinear_equations（4 章 非線形方程式）"）を返す."""
    if folder.name == "exercises":
        return "exercises（確認問題の解答）"
    rst = _SOURCE / f"{folder.name}.rst"
    if not rst.exists():
        return folder.name
    lines = rst.read_text(encoding="utf-8").splitlines()
    title = next((lines[i - 1] for i in range(1, len(lines)) if set(lines[i]) == {"="}), "")
    return f"{folder.name}（{int(folder.name[2:4])} 章 {title}）"


def _write_sample_list() -> None:
    """付録 D に取り込むサンプルの一覧（list-table）を生成する."""
    lines: list[str] = []
    for folder in sorted(p for p in _EXAMPLES.iterdir() if p.is_dir() and not p.name.startswith(".")):
        files = sorted(folder.glob("*.py"))
        if not files:
            continue
        lines += [
            f".. list-table:: {_folder_caption(folder)}",
            "   :header-rows: 1",
            "   :widths: 35 65",
            "",
            "   * - ファイル",
            "     - 内容",
        ]
        for path in files:
            lines += [
                f"   * - :download:`{path.name} <../examples/{folder.name}/{path.name}>`",
                f"     - {_summary(path)}",
            ]
        lines.append("")
    (_GENERATED / "sample_list.inc").write_text("\n".join(lines), encoding="utf-8")


def _make_examples_zip() -> None:
    """examples フォルダのサンプルを ZIP にまとめる."""
    target = _GENERATED / "examples.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(_EXAMPLES.rglob("*")):
            if path.is_file() and path.suffix in (".py", ".cfg") and "cache" not in str(path):
                zf.write(path, Path("examples") / path.relative_to(_EXAMPLES))


# 本文から図・実行結果・ダウンロードを参照するため、文書の読み込みより前に生成する
_GENERATED.mkdir(exist_ok=True)
_build_assets()
# 章を絞ったビルド（環境変数 NA_ONLY）では、一覧と ZIP は無い場合だけ作る
_PARTIAL = bool(os.environ.get("NA_ONLY"))
if not (_PARTIAL and (_GENERATED / "sample_list.inc").exists()):
    _write_sample_list()
if not (_PARTIAL and (_GENERATED / "examples.zip").exists()):
    _make_examples_zip()


def _remove_empty_sources(app: Sphinx, exception: Exception | None) -> None:
    """html_copy_source = False でも作られる空の _sources フォルダを消す."""
    sources = Path(app.outdir) / "_sources"
    if exception is None and sources.is_dir() and not any(sources.iterdir()):
        sources.rmdir()


def setup(app: Sphinx) -> None:
    """ビルド後の処理を登録する."""
    app.connect("build-finished", _remove_empty_sources)
