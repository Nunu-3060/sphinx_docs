# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from docutils import nodes
from docutils.parsers.rst import directives
from sphinx.application import Sphinx
from sphinx.errors import ExtensionError
from sphinx.util import logging
from sphinx.util.docutils import SphinxDirective

# -- Project information -----------------------------------------------------

project = "反応拡散系とパターン形成"
copyright = "2026, Nunu_3060"
author = "Nunu_3060"

version = "1.0"
release = "1.0"

# -- General configuration ---------------------------------------------------

extensions = [
    "sphinx.ext.mathjax",
    "sphinx.ext.githubpages",  # .nojekyll を出力する
    "sphinx.ext.graphviz",
    "sphinx_copybutton",
]

templates_path: list[str] = []
exclude_patterns: list[str] = ["_scripts"]

language = "ja"

# 図・表・コードに番号を付け、:numref: で参照できるようにする。
numfig = True
numfig_format = {"figure": "図 %s", "table": "表 %s", "code-block": "リスト %s", "section": "%s 節"}

# WebGL のデモはビルドの最後に _static/webgl へコピーするので、linkcheck の対象から外す。
linkcheck_ignore = [r"_static/webgl/.*"]
linkcheck_timeout = 20

graphviz_output_format = "svg"
graphviz_dot_args = ["-Gfontname=Meiryo", "-Nfontname=Meiryo", "-Efontname=Meiryo"]

# -- Options for HTML output -------------------------------------------------

html_theme = "sphinx_rtd_theme"
html_static_path = ["_static"]
html_css_files = ["custom.css"]
html_title = project
# 出力された HTML から rst のソースを閲覧できないようにする。
html_copy_source = False
html_show_sourcelink = False

# -- Paths -------------------------------------------------------------------

SOURCE_DIR = Path(__file__).resolve().parent
PROJECT_DIR = SOURCE_DIR.parent
EXAMPLES_DIR = PROJECT_DIR / "examples"
WEBGL_DIR = EXAMPLES_DIR / "webgl"
SCRIPTS_DIR = SOURCE_DIR / "_scripts"
GENERATED_DIR = SOURCE_DIR / "_generated"
DOWNLOADS_DIR = GENERATED_DIR / "downloads"

logger = logging.getLogger(__name__)

# -- Generate figures and videos ---------------------------------------------
#
# _scripts/ のスクリプト（common.py 以外）を実行し、図・動画・表を _generated/<スクリプト名>/ に
# 出力させる。スクリプトと、それが import するモジュール（_scripts と examples の中）のどれよりも
# 新しい出力があれば、実行を省く。build フォルダーを消しても _generated は残るので、
# 2 回目以降のビルドは速い。
#
# 環境変数:
#   RD_NO_GENERATE=1     生成を行わない（既にある _generated をそのまま使う）
#   RD_ONLY=a.py,b.py    指定したスクリプトだけを対象にする

_IMPORT_PATTERN = re.compile(r"^(?:from\s+(\w+)\s+import|import\s+(\w+))", re.MULTILINE)


def _dependencies(script: Path, seen: set[Path] | None = None) -> set[Path]:
    """script と、それが import する _scripts・examples 内のモジュールを再帰的に集める。"""
    seen = set() if seen is None else seen
    if script in seen:
        return seen
    seen.add(script)
    for match in _IMPORT_PATTERN.finditer(script.read_text(encoding="utf-8")):
        name = match.group(1) or match.group(2)
        for folder in (SCRIPTS_DIR, EXAMPLES_DIR):
            module = folder / f"{name}.py"
            if module.is_file():
                _dependencies(module, seen)
    return seen


def _figure_scripts() -> list[Path]:
    only = {name.strip() for name in os.environ.get("RD_ONLY", "").split(",") if name.strip()}
    scripts = []
    for path in sorted(SCRIPTS_DIR.glob("*.py")):
        if path.name == "common.py" or (only and path.name not in only):
            continue
        scripts.append(path)
    return scripts


def _is_up_to_date(script: Path) -> bool:
    stamp = GENERATED_DIR / script.stem / ".stamp"
    if not stamp.is_file():
        return False
    newest = max(path.stat().st_mtime for path in _dependencies(script))
    return stamp.stat().st_mtime >= newest


def _run_script(script: Path) -> str | None:
    """script を実行する。失敗したらエラーの内容を返す。"""
    output = GENERATED_DIR / script.stem
    shutil.rmtree(output, ignore_errors=True)
    env = {
        **os.environ,
        "PYTHONIOENCODING": "utf-8",
        "MPLBACKEND": "Agg",
        "PYTHONPATH": os.pathsep.join([str(EXAMPLES_DIR), os.environ.get("PYTHONPATH", "")]),
    }
    result = subprocess.run(
        [sys.executable, str(script), str(GENERATED_DIR)],
        cwd=SCRIPTS_DIR,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        env=env,
    )
    if result.returncode != 0:
        return f"{script.name}:\n{result.stdout}\n{result.stderr}"
    for line in result.stdout.splitlines():
        if line.strip():
            logger.info(f"  {script.name}: {line}")
    (output / ".stamp").touch()
    return None


def generate_figures(app: Sphinx) -> None:
    if os.environ.get("RD_NO_GENERATE"):
        return
    GENERATED_DIR.mkdir(exist_ok=True)
    targets = [script for script in _figure_scripts() if not _is_up_to_date(script)]
    if not targets:
        return
    logger.info(f"図と動画を生成する（{len(targets)} 本のスクリプト。初回は数分かかる）")
    # 重いスクリプトから先に始めると、全体が早く終わる。
    heavy = ("ch10", "ch13", "ch14", "ch11", "ch08")
    targets.sort(key=lambda p: next((i for i, h in enumerate(heavy) if p.name.startswith(h)), len(heavy)))
    with ThreadPoolExecutor(max_workers=max(2, (os.cpu_count() or 4) // 2)) as executor:
        errors = [error for error in executor.map(_run_script, targets) if error]
    if errors:
        raise ExtensionError("図・動画の生成に失敗した。\n" + "\n".join(errors))


# -- Archive for download ----------------------------------------------------

_EXCLUDED_DIRS = {"__pycache__", ".mypy_cache", "out"}


def create_archive(app: Sphinx) -> None:
    """サンプルコード一式を zip にまとめる。"""
    DOWNLOADS_DIR.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(DOWNLOADS_DIR / "examples.zip", "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(EXAMPLES_DIR.rglob("*")):
            relative = path.relative_to(EXAMPLES_DIR)
            if path.is_file() and not _EXCLUDED_DIRS.intersection(relative.parts):
                archive.write(path, (Path("examples") / relative).as_posix())


# -- Video directive ---------------------------------------------------------
#
#   .. video:: _generated/ch07_turing/schnakenberg_2d.mp4
#      :width: 480
#
#      説明文（省略可）
#
# 動画は _static/videos/<スクリプト名>__<ファイル名> にコピーし、<video> タグで埋め込む。
# 本文のページはすべて source 直下に置くので、相対パスは _static/... でよい。


def _video_name(path: str) -> str:
    relative = Path(path)
    return f"{relative.parent.name}__{relative.name}"


class VideoDirective(SphinxDirective):
    required_arguments = 1
    has_content = True
    option_spec = {"width": directives.positive_int}

    def run(self) -> list[nodes.Node]:
        path = self.arguments[0]
        source = SOURCE_DIR / path
        if not source.is_file():
            logger.warning(f"動画が見つからない: {path}", location=self.get_location())
        self.env.note_dependency(str(source))
        videos: set[str] = getattr(self.env, "rd_videos", set())
        videos.add(path)
        self.env.rd_videos = videos  # type: ignore[attr-defined]
        width = self.options.get("width", 480)
        html = (
            f'<div class="video-figure"><video src="_static/videos/{_video_name(path)}" width="{width}" '
            'autoplay loop muted playsinline controls preload="metadata"></video>'
        )
        if self.content:
            caption = " ".join(line.strip() for line in self.content)
            html += f'<p class="caption"><span class="caption-text">{caption}</span></p>'
        html += "</div>"
        return [nodes.raw("", html, format="html")]


def merge_videos(app: Sphinx, env: object, docnames: list[str], other: object) -> None:
    """並列ビルドのとき、各プロセスで集めた動画の一覧をまとめる。"""
    videos: set[str] = getattr(env, "rd_videos", set())
    videos |= getattr(other, "rd_videos", set())
    env.rd_videos = videos  # type: ignore[attr-defined]


# -- Copy videos and WebGL demos, check the output size ----------------------

# GitHub は 50 MB を超えるファイルに警告を出す。それより十分小さい上限を設ける。
_SIZE_LIMITS = {".mp4": 2.0, ".png": 0.3, ".zip": 1.0}
_TOTAL_LIMIT_MB = 30.0


def finish_build(app: Sphinx, exception: Exception | None) -> None:
    if exception is not None or app.builder.format != "html":
        return
    outdir = Path(app.outdir)
    # html_copy_source = False でも空の _sources フォルダーが作られるので、消しておく。
    sources_dir = outdir / "_sources"
    if sources_dir.is_dir() and not any(sources_dir.iterdir()):
        sources_dir.rmdir()

    videos_dir = outdir / "_static" / "videos"
    videos_dir.mkdir(parents=True, exist_ok=True)
    for path in sorted(getattr(app.env, "rd_videos", set())):
        source = SOURCE_DIR / path
        if source.is_file():
            shutil.copy2(source, videos_dir / _video_name(path))

    # WebGL のデモは、ブラウザーでそのまま開けるように HTML ファイルごとコピーする。
    webgl_dir = outdir / "_static" / "webgl"
    webgl_dir.mkdir(parents=True, exist_ok=True)
    for path in WEBGL_DIR.glob("*.html"):
        shutil.copy2(path, webgl_dir / path.name)

    total = 0.0
    for path in outdir.rglob("*"):
        if not path.is_file():
            continue
        size_mb = path.stat().st_size / 1024 / 1024
        total += size_mb
        limit = _SIZE_LIMITS.get(path.suffix.lower())
        if limit is not None and size_mb > limit:
            logger.warning(f"ファイルが大きい（{size_mb:.2f} MB > {limit} MB）: {path.relative_to(outdir)}")
    logger.info(f"出力の合計: {total:.1f} MB")
    if total > _TOTAL_LIMIT_MB:
        logger.warning(f"出力の合計が大きい（{total:.1f} MB > {_TOTAL_LIMIT_MB} MB）")


def setup(app: Sphinx) -> None:
    app.add_directive("video", VideoDirective)
    app.connect("builder-inited", generate_figures)
    app.connect("builder-inited", create_archive)
    app.connect("env-merge-info", merge_videos)
    app.connect("build-finished", finish_build)
