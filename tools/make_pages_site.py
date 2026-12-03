"""各 Sphinx プロジェクトのビルド結果を、グループごとの GitHub Pages 公開用フォルダーにまとめる。

グループと所属する文書は ``tools/categories.toml`` に書く。
リポジトリ直下（tools の親フォルダー）の ``projects/*/build/html`` を、グループごとに
``<出力先>/sphinx_docs_<グループ>/docs/<プロジェクト>/`` にコピーし、
次のファイルを各グループの docs の直下に作成する。

コピーは変更のあった文書だけ行う。ビルド結果と出力先の各ファイルの
相対パス・サイズ・更新日時を比べ（コピーでは更新日時もそのまま写す）、
1 つでも違えば（追加・削除を含む）その文書のフォルダーを作り直す。
categories.toml から外した文書など、グループに無いフォルダーは出力先から削除する。
``--force`` を付けると、全文書をコピーし直す。
``<出力先>`` の既定は categories.toml の output_root で、
``sphinx_docs_<グループ>`` が 1 つの公開用リポジトリになる。

* ``index.html``: グループの各文書へのリンクを並べたトップページ
  （見出しは categories.toml の title、各文書の名前は conf.py の project）
* ``.nojekyll``: GitHub Pages の Jekyll 処理を無効にする
  （無いと ``_static`` などアンダースコアで始まるフォルダーが公開されない。
  公開するフォルダーの直下に必要で、各文書のフォルダー内の .nojekyll では効かない）

コピー後に、html 内の相対リンク（href, src）の参照先が存在するかを調べる
（ダウンロード用ファイルを置く ``_downloads`` 内の html は対象外）。
調べるのは、コピーし直した文書とグループの index.html だけとする
（``--force`` のときは全件）。
GitHub Pages は Windows と違ってファイル名の大文字・小文字を区別するため、
大文字・小文字だけが異なるリンクも問題として表示する。

使い方::

    python tools/run_build_html.py        # 先に全文書をビルドしておく
    python tools/make_pages_site.py       # categories.toml の output_root に出力する
    python tools/make_pages_site.py -o site
    python tools/make_pages_site.py --force   # 全文書をコピーし直し、全リンクを調べる
"""

from __future__ import annotations

import argparse
import functools
import html
import os
import shutil
import sys
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from sphinx_projects import (
    HTML_RELATIVE_DIR,
    INDEX_NAME,
    PAGES_DIR_NAME,
    ROOT_DIR,
    Category,
    conf_path_of,
    get_projects_dir,
    load_categories,
    read_project_name,
)

# 出力先に残してよい、このスクリプトが作らないファイル（GitHub Pages の設定）
KEEP_IN_OUTPUT = {"CNAME"}
# グループの公開フォルダーの直下に、このスクリプトが作るファイル
NOJEKYLL_NAME = ".nojekyll"
GENERATED_FILES = {INDEX_NAME, NOJEKYLL_NAME}

INDEX_TEMPLATE = """\
<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title} 文書一覧</title>
<style>
  body {{
    margin: 0 auto;
    max-width: 48rem;
    padding: 2rem 1rem;
    font-family: "Segoe UI", "Hiragino Sans", "Meiryo", sans-serif;
    line-height: 1.6;
    color: #222;
    background: #fff;
  }}
  h1 {{ font-size: 1.6rem; border-bottom: 2px solid #2980b9; }}
  .description {{ color: #555; }}
  ul {{ padding-left: 0; list-style: none; }}
  li {{ margin: 0.4rem 0; }}
  a {{
    display: block;
    padding: 0.6rem 0.9rem;
    border: 1px solid #ddd;
    border-radius: 6px;
    color: #2980b9;
    text-decoration: none;
  }}
  a:hover {{ background: #f3f8fc; }}
  @media (prefers-color-scheme: dark) {{
    body {{ color: #ddd; background: #1e1e1e; }}
    .description {{ color: #aaa; }}
    a {{ border-color: #444; color: #6ab0de; }}
    a:hover {{ background: #26303a; }}
  }}
</style>
</head>
<body>
<h1>{title} 文書一覧</h1>
<p class="description">{description}</p>
<ul>
{items}
</ul>
</body>
</html>
"""


class LinkCollector(HTMLParser):
    """html から href / src 属性の値を集める。"""

    def __init__(self) -> None:
        super().__init__()
        self.links: list[str] = []

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        for name, value in attrs:
            if name in ("href", "src") and value:
                self.links.append(value)


def remove_path(path: Path) -> None:
    """ファイルまたはフォルダーを削除する。"""
    if path.is_dir() and not path.is_symlink():
        shutil.rmtree(path)
    else:
        path.unlink()


def remove_stale(output: Path, keep: set[str]) -> list[str]:
    """出力先の直下から、keep・KEEP_IN_OUTPUT・GENERATED_FILES 以外を削除する。

    削除した名前を返す。出力先が無ければ作成する。
    """
    output.mkdir(parents=True, exist_ok=True)
    removed: list[str] = []
    for child in sorted(output.iterdir()):
        if child.name in keep | KEEP_IN_OUTPUT | GENERATED_FILES:
            continue
        remove_path(child)
        removed.append(child.name)
    return removed


def tree_manifest(directory: Path) -> dict[str, tuple[int, int]]:
    """フォルダー内の全ファイルの {相対パス: (サイズ, 更新日時 ns)} を返す。"""
    manifest: dict[str, tuple[int, int]] = {}
    for root, _dirs, files in os.walk(directory):
        for name in files:
            path = Path(root) / name
            stat = path.stat()
            relative = path.relative_to(directory).as_posix()
            manifest[relative] = (stat.st_size, stat.st_mtime_ns)
    return manifest


def is_same_tree(source: Path, destination: Path) -> bool:
    """destination が source のコピーと一致する（変更が無い）か調べる。"""
    if not destination.is_dir() or destination.is_symlink():
        return False
    return tree_manifest(source) == tree_manifest(destination)


def write_if_changed(path: Path, text: str) -> bool:
    """内容が変わるときだけ（UTF-8 で）書き込み、書き込んだら True を返す。

    改行コードは write_text の既定（OS の改行コード）のままにする。
    """
    expected = text.replace("\n", os.linesep).encode("utf-8")
    if path.is_file() and path.read_bytes() == expected:
        return False
    path.write_text(text, encoding="utf-8")
    return True


def render_index(category: Category, entries: list[tuple[str, str]]) -> str:
    """グループのトップページの html を作成する。"""
    items = "\n".join(
        f'<li><a href="{html.escape(folder)}/index.html">'
        f"{html.escape(' '.join(title.split()))}</a></li>"
        for title, folder in entries
    )
    return INDEX_TEMPLATE.format(
        title=html.escape(category.title),
        description=html.escape(category.description),
        items=items,
    )


@functools.lru_cache(maxsize=None)
def list_dir(directory: Path) -> frozenset[str]:
    """フォルダー内のファイル名・フォルダー名を返す（結果はキャッシュする）。"""
    try:
        return frozenset(os.listdir(directory))
    except OSError:
        return frozenset()


def exists_exact_case(path: Path, root: Path) -> bool:
    """root 以下の path が、大文字・小文字まで一致して存在するか調べる。"""
    try:
        parts = path.relative_to(root).parts
    except ValueError:
        return False
    current = root
    for part in parts:
        if part not in list_dir(current):
            return False
        current = current / part
    return True


def iter_pages(root: Path, targets: list[str] | None) -> list[Path]:
    """root 以下で調べる html を返す。

    targets が None なら全件、それ以外は root 直下の targets（ファイルまたは
    フォルダー）以下の html に限る。
    """
    if targets is None:
        return sorted(root.rglob("*.html"))
    pages: list[Path] = []
    for name in targets:
        target = root / name
        if target.is_dir():
            pages.extend(target.rglob("*.html"))
        elif target.is_file() and target.suffix == ".html":
            pages.append(target)
    return sorted(pages)


def check_links(output: Path, targets: list[str] | None = None) -> list[str]:
    """出力先の html の相対リンクを調べ、問題のあるものを返す。

    targets を指定すると、出力先の直下にあるそれらのファイル・フォルダーの
    html だけを調べる（リンク先の存在は出力先全体で確かめる）。
    """
    root = output.resolve()
    problems: list[str] = []
    for page in iter_pages(root, targets):
        if "_downloads" in page.relative_to(root).parts:
            continue  # ダウンロード用のサンプルファイルはページではない
        collector = LinkCollector()
        collector.feed(page.read_text(encoding="utf-8", errors="replace"))
        for link in collector.links:
            parts = urlsplit(link)
            if parts.scheme or parts.netloc or not parts.path:
                continue  # 外部リンク・ページ内リンク
            if parts.path.startswith("/"):
                problems.append(f"{page.relative_to(root)}: 絶対パス {link}")
                continue
            target = (page.parent / unquote(parts.path)).resolve()
            if target.is_dir():
                target = target / INDEX_NAME
            if not exists_exact_case(target, root):
                problems.append(f"{page.relative_to(root)}: リンク切れ {link}")
    return problems


def check_output(output: Path, base_dir: Path) -> None:
    """出力先がリポジトリ直下（base_dir）や projects フォルダーと重ならないか調べる。

    出力先からはグループに無いファイル・フォルダーを削除するため、
    プロジェクトを含む場所は拒否する。
    """
    projects_dir = get_projects_dir(base_dir).resolve()
    resolved = output.resolve()
    if resolved == base_dir.resolve() or resolved == projects_dir or (
        projects_dir in resolved.parents or resolved in projects_dir.parents
    ):
        raise SystemExit(
            f"出力先に {resolved} は指定できません"
            "（リポジトリ直下と projects フォルダーに重なる場所は不可）。"
        )


@dataclass
class SiteResult:
    """1 グループの公開フォルダーの更新結果。"""

    # 出力先にある文書（一覧に並べた文書）
    published: list[str] = field(default_factory=list)
    # コピーした（新規・変更のあった）文書
    copied: list[str] = field(default_factory=list)
    # 出力先から削除したファイル・フォルダー
    removed: list[str] = field(default_factory=list)
    # ビルド結果が無いため省略した文書
    missing: list[str] = field(default_factory=list)
    # index.html を書き換えたか
    index_updated: bool = False


def make_category_site(
    category: Category, output: Path, force: bool = False
) -> SiteResult:
    """1 グループの公開フォルダーを、変更のあった文書だけコピーして更新する。

    force が True なら、変更の有無にかかわらず全文書をコピーし直す。
    """
    result = SiteResult()
    entries: list[tuple[str, str]] = []
    available = [
        project
        for project in category.projects
        if (project / HTML_RELATIVE_DIR / INDEX_NAME).is_file()
    ]
    result.missing = [
        project.name for project in category.projects if project not in available
    ]
    # ビルド結果の無い文書は、以前のコピーも残さない（一覧と内容をそろえる）
    result.removed = remove_stale(output, {project.name for project in available})
    for project in available:
        html_dir = project / HTML_RELATIVE_DIR
        destination = output / project.name
        if force or not is_same_tree(html_dir, destination):
            if destination.exists() or destination.is_symlink():
                remove_path(destination)
            # copytree（copy2）は更新日時も写すので、次回は is_same_tree で一致する
            shutil.copytree(html_dir, destination)
            result.copied.append(project.name)
        title = read_project_name(conf_path_of(project)) or project.name
        entries.append((title, project.name))
        result.published.append(project.name)

    result.index_updated = write_if_changed(
        output / INDEX_NAME, render_index(category, entries)
    )
    write_if_changed(output / NOJEKYLL_NAME, "")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="出力先のフォルダー（既定: categories.toml の output_root）",
    )
    parser.add_argument(
        "--skip-link-check", action="store_true", help="リンクの確認を省く"
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="変更の無い文書もコピーし直し、全文書のリンクを調べる",
    )
    args = parser.parse_args()

    base_dir = ROOT_DIR
    categories = load_categories(base_dir)
    output_root: Path = args.output or categories.output_root
    outputs = [
        output_root / category.repository_name / PAGES_DIR_NAME
        for category in categories.items
    ]
    for output in outputs:
        check_output(output, base_dir)

    failed = False
    total = 0
    total_copied = 0
    for category, output in zip(categories.items, outputs):
        result = make_category_site(category, output, force=args.force)
        total += len(result.published)
        total_copied += len(result.copied)
        index_state = "更新" if result.index_updated else "変更なし"
        print(f"{output}: {len(result.published)} 件中 "
              f"{len(result.copied)} 件をコピーしました"
              f"（index.html: {index_state}）。")
        for name in result.copied:
            print(f"  コピー: {name}")
        for name in result.removed:
            print(f"  削除: {name}")
        for name in result.missing:
            print(f"  ビルド結果がないため省略: {name}（先にビルドしてください）")
        failed = failed or bool(result.missing)

        if not args.skip_link_check:
            # 変更の無い文書は前回までに調べているので、コピーした分だけ調べる
            targets = None if args.force else [INDEX_NAME, *result.copied]
            problems = check_links(output, targets)
            for problem in problems:
                print(f"  {problem}")
            scope = "全件" if targets is None else f"{len(result.copied)} 文書と index.html"
            print(f"  リンクの確認（{scope}）: 問題 {len(problems)} 件")
            failed = failed or bool(problems)
    print(f"合計 {len(outputs)} グループ、{total} 件の文書のうち "
          f"{total_copied} 件をコピーしました。")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
