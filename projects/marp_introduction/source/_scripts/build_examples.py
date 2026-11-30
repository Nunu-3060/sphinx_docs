"""examples のサンプルを marp-cli で変換し、HTML から閲覧・ダウンロードできる形にまとめる.

conf.py からビルドの開始時に呼び出す。単独でも実行できる。

    python build_examples.py

処理の流れは次のとおり。

1. examples を source/_generated/site/examples にコピーする（html_extra_path で build/html に配置される）。
2. スライドで使う画像素材を描き、Graphviz の .dot を .png に変換する。
3. 各スライドを HTML・PDF・PNG に変換する。PNG は本文の図として source/_generated/slides に置く。
4. examples 一式と生成した画像素材を examples.zip にまとめる。

marp-cli がローカルの画像を読み込むと警告が出るため、PDF と PNG に変換するときは、画像をデータ URI に
埋め込んだ一時ファイルを変換する。markdown-it はデータ URI のうち PNG・JPEG・GIF・WebP しか受け付けないため、
画像素材は PNG で用意する。marp-cli の出力に警告またはエラーが含まれていたら BuildError を送出する。
"""

from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from PIL import Image

import generate_assets

SCRIPT_PATH = Path(__file__).resolve()
ASSET_SCRIPT_PATH = SCRIPT_PATH.with_name('generate_assets.py')
SOURCE_DIR = SCRIPT_PATH.parent.parent
PROJECT_DIR = SOURCE_DIR.parent
EXAMPLES_DIR = PROJECT_DIR / 'examples'
GENERATED_DIR = SOURCE_DIR / '_generated'
SITE_DIR = GENERATED_DIR / 'site'
SITE_EXAMPLES_DIR = SITE_DIR / 'examples'
SLIDE_IMAGE_DIR = GENERATED_DIR / 'slides'
CACHE_PATH = GENERATED_DIR / 'cache.json'
ZIP_PATH = SITE_DIR / 'examples.zip'

# 画像素材を書き出すディレクトリ（examples からの相対パス）
ASSET_DIR = '04_images/img'

# コピーや圧縮の対象から外すディレクトリ名
IGNORED_DIRS = {'node_modules', '__pycache__', 'dist'}

# marp-cli の 1 回の実行にかける時間の上限（秒）
TIMEOUT = 300

# 同時に実行する marp-cli の数（それぞれがブラウザを起動する）
MAX_WORKERS = 4

# 本文に載せる PNG の大きさの上限（バイト）。超えたら減色して小さくする
MAX_PNG_BYTES = 200 * 1024

IMAGE_MIME_TYPES = {
    '.png': 'image/png',
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.gif': 'image/gif',
    '.webp': 'image/webp',
}

# Markdown の画像の記法 ![代替テキスト](パス)
IMAGE_PATTERN = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)\)')


class BuildError(Exception):
    """サンプルの変換に失敗したことを表す."""


@dataclass(frozen=True)
class Deck:
    """変換する 1 つのスライドの設定."""

    markdown: str
    """examples からの相対パス."""
    config: str | None = None
    """marp-cli の設定ファイル（examples からの相対パス）。None なら設定ファイルを読まない."""
    theme_set: str | None = None
    """追加のテーマ CSS を置いたディレクトリ（examples からの相対パス）."""
    extra_outputs: tuple[str, ...] = field(default_factory=tuple)
    """HTML・PDF・PNG のほかに出力する形式（'notes' のみ対応）."""

    @property
    def path(self) -> Path:
        return SITE_EXAMPLES_DIR / self.markdown

    @property
    def key(self) -> str:
        return self.markdown

    @property
    def image_prefix(self) -> Path:
        """PNG の出力先。01_first/first.md なら slides/01_first/first（.001.png などが付く）."""
        return SLIDE_IMAGE_DIR / Path(self.markdown).with_suffix('')


DECKS: tuple[Deck, ...] = (
    Deck('01_first/first.md'),
    Deck('02_basics/basics.md', extra_outputs=('notes',)),
    Deck('03_directives/directives.md'),
    Deck('03_directives/heading_divider.md'),
    Deck('03_directives/size_4x3.md'),
    Deck('04_images/images.md'),
    Deck('05_style/builtin_gaia.md'),
    Deck('05_style/builtin_uncover.md'),
    Deck('05_style/style.md'),
    Deck('06_theme/minimal.md', theme_set='06_theme/themes'),
    Deck('06_theme/my_theme.md', theme_set='06_theme/themes'),
    Deck('07_extensions/extensions.md'),
    Deck('07_extensions/katex.md'),
    Deck('08_cli/cli_demo.md', config='08_cli/marp.config.mjs'),
    Deck('10_engine/engine_demo.md', config='10_engine/marp.config.mjs'),
    Deck('template/slides/template.md', config='template/marp.config.mjs'),
)


def find_command(name: str, env_name: str) -> str:
    """実行ファイルのパスを返す。環境変数 env_name があればその値を使う."""
    env = os.environ.get(env_name)
    if env:
        return env
    found = shutil.which(name)
    if found is None:
        raise BuildError(f'{name} が見つからない')
    return found


def iter_files(root: Path) -> list[Path]:
    """root 以下のファイルを、無視するディレクトリを除いて列挙する."""
    files: list[Path] = []
    for path in sorted(root.rglob('*')):
        if path.is_file() and not IGNORED_DIRS.intersection(path.relative_to(root).parts):
            files.append(path)
    return files


def stage_examples() -> None:
    """examples を site/examples にコピーする。変換結果は消さずに残す."""
    for src in iter_files(EXAMPLES_DIR):
        dst = SITE_EXAMPLES_DIR / src.relative_to(EXAMPLES_DIR)
        dst.parent.mkdir(parents=True, exist_ok=True)
        if not dst.exists() or dst.read_bytes() != src.read_bytes():
            shutil.copyfile(src, dst)


def render_graphviz() -> list[Path]:
    """site/examples の .dot を .png に変換し、出力したファイルを返す."""
    dot_files = sorted(SITE_EXAMPLES_DIR.rglob('*.dot'))
    if not dot_files:
        return []
    dot = find_command('dot', 'GRAPHVIZ_DOT')
    outputs: list[Path] = []
    for dot_file in dot_files:
        png = dot_file.with_suffix('.png')
        outputs.append(png)
        if png.exists() and png.stat().st_mtime >= dot_file.stat().st_mtime:
            continue
        result = subprocess.run([dot, '-Tpng', '-Gdpi=144', str(dot_file), '-o', str(png)], capture_output=True,
                                text=True, encoding='utf-8', errors='replace', timeout=TIMEOUT, check=False)
        if result.returncode != 0 or result.stderr.strip():
            raise BuildError(f'{dot_file.name} を変換できなかった: {result.stderr.strip()}')
    return outputs


def deck_hash(deck: Deck) -> str:
    """スライドの変換結果に影響するファイルの内容からハッシュ値を作る."""
    digest = hashlib.sha256(SCRIPT_PATH.read_bytes() + ASSET_SCRIPT_PATH.read_bytes())
    # 元の examples のうち、スライドと同じディレクトリ、設定ファイルとテーマのディレクトリを対象にする。
    # site/examples には変換結果も置かれるため、ハッシュの計算には使わない
    roots = {(EXAMPLES_DIR / deck.markdown).parent}
    if deck.config is not None:
        roots.add((EXAMPLES_DIR / deck.config).parent)
    if deck.theme_set is not None:
        roots.add(EXAMPLES_DIR / deck.theme_set)
    for root in sorted(roots):
        for path in iter_files(root):
            digest.update(str(path.relative_to(EXAMPLES_DIR)).encode('utf-8'))
            digest.update(path.read_bytes())
    return digest.hexdigest()


def inline_images(markdown: Path) -> str:
    """Markdown 中のローカル画像をデータ URI に置き換えた文字列を返す."""
    text = markdown.read_text(encoding='utf-8')

    def replace(match: re.Match[str]) -> str:
        alt, target = match.group(1), match.group(2)
        image = markdown.parent / target
        mime = IMAGE_MIME_TYPES.get(image.suffix.lower())
        if mime is None or '://' in target or not image.is_file():
            return match.group(0)
        data = base64.b64encode(image.read_bytes()).decode('ascii')
        return f'![{alt}](data:{mime};base64,{data})'

    return IMAGE_PATTERN.sub(replace, text)


def run_marp(marp: str, deck: Deck, markdown: Path, args: list[str]) -> None:
    """marp-cli を実行する。失敗した場合と、警告やエラーが出力された場合は BuildError を送出する."""
    # marp-cli は標準入力からも Markdown を読もうとするため、--no-stdin で止める
    command = [marp, '--no-stdin']
    if deck.config is None:
        command.append('--no-config-file')
    else:
        command.extend(['--config-file', str(SITE_EXAMPLES_DIR / deck.config)])
    command.extend([str(markdown), *args])
    # --theme-set は複数の値を取るので、入力ファイルを吸い込まないよう最後に置く
    if deck.theme_set is not None:
        command.extend(['--theme-set', str(SITE_EXAMPLES_DIR / deck.theme_set)])
    try:
        result = subprocess.run(command, cwd=markdown.parent, stdin=subprocess.DEVNULL, capture_output=True,
                                text=True, encoding='utf-8', errors='replace', timeout=TIMEOUT, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise BuildError(f'marp-cli を実行できなかった: {exc}') from exc
    output = result.stdout + result.stderr
    if result.returncode != 0 or 'WARN' in output or 'ERROR' in output:
        raise BuildError(f'{deck.markdown} の変換で問題が起きた（終了コード {result.returncode}）:\n{output.strip()}')


def shrink_png(path: Path) -> None:
    """PNG が大きすぎる場合に 256 色に減色して保存し直す."""
    if path.stat().st_size <= MAX_PNG_BYTES:
        return
    with Image.open(path) as image:
        reduced = image.convert('RGB').quantize(colors=256, method=Image.Quantize.MEDIANCUT)
    reduced.save(path, optimize=True)


def convert_deck(marp: str, deck: Deck) -> list[Path]:
    """1 つのスライドを HTML・PDF・PNG（と指定された形式）に変換し、出力したファイルを返す."""
    source = deck.path
    stem = source.stem
    html = source.with_suffix('.html')
    pdf = source.with_suffix('.pdf')
    run_marp(marp, deck, source, ['--output', str(html)])
    outputs = [html]
    if 'notes' in deck.extra_outputs:
        notes = source.with_suffix('.txt')
        run_marp(marp, deck, source, ['--notes', '--output', str(notes)])
        outputs.append(notes)

    # PDF と PNG はブラウザで描画するため、画像を埋め込んだ一時ファイルを変換する
    inlined = source.with_name(f'.inline_{stem}.md')
    inlined.write_text(inline_images(source), encoding='utf-8')
    try:
        run_marp(marp, deck, inlined, ['--pdf', '--output', str(pdf)])
        deck.image_prefix.parent.mkdir(parents=True, exist_ok=True)
        for old in deck.image_prefix.parent.glob(f'{stem}.*.png'):
            old.unlink()
        run_marp(marp, deck, inlined, ['--images', 'png', '--output', str(deck.image_prefix.with_suffix('.png'))])
    finally:
        inlined.unlink()
    images = sorted(deck.image_prefix.parent.glob(f'{stem}.*.png'))
    for image in images:
        shrink_png(image)
    outputs.extend([pdf, *images])
    missing = [path.name for path in outputs if not path.exists()]
    if missing or not images:
        raise BuildError(f'{deck.markdown} の変換結果が見つからない: {missing or "PNG"}')
    return outputs


def load_cache() -> dict[str, str]:
    if not CACHE_PATH.exists():
        return {}
    data = json.loads(CACHE_PATH.read_text(encoding='utf-8'))
    return {str(key): str(value) for key, value in data.items()}


def outputs_exist(deck: Deck) -> bool:
    source = deck.path
    if not source.with_suffix('.html').exists() or not source.with_suffix('.pdf').exists():
        return False
    return any(deck.image_prefix.parent.glob(f'{source.stem}.*.png'))


def make_zip(generated: list[Path]) -> None:
    """examples 一式と生成した画像素材を examples.zip にまとめる（変換したスライドは含めない）."""
    with zipfile.ZipFile(ZIP_PATH, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        for path in iter_files(EXAMPLES_DIR):
            archive.write(path, Path('examples') / path.relative_to(EXAMPLES_DIR))
        for path in generated:
            archive.write(path, Path('examples') / path.relative_to(SITE_EXAMPLES_DIR))


def build_all() -> int:
    """すべてのサンプルを変換し、新たに変換したスライドの数を返す."""
    marp = find_command('marp', 'MARP_CLI')
    SITE_EXAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    SLIDE_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    stage_examples()
    generated = generate_assets.generate(SITE_EXAMPLES_DIR / ASSET_DIR) + render_graphviz()

    cache = load_cache()
    hashes = {deck.key: deck_hash(deck) for deck in DECKS}
    targets = [deck for deck in DECKS if cache.get(deck.key) != hashes[deck.key] or not outputs_exist(deck)]
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {deck.key: executor.submit(convert_deck, marp, deck) for deck in targets}
        errors: list[str] = []
        for key, future in futures.items():
            try:
                future.result()
                cache[key] = hashes[key]
            except BuildError as exc:
                cache.pop(key, None)
                errors.append(str(exc))
    CACHE_PATH.write_text(json.dumps(cache, indent=2, sort_keys=True), encoding='utf-8')
    if errors:
        raise BuildError('\n\n'.join(errors))
    make_zip(generated)
    return len(targets)


def main() -> int:
    try:
        count = build_all()
    except BuildError as exc:
        print(f'error: {exc}', file=sys.stderr)
        return 1
    print(f'converted: {count} decks')
    return 0


if __name__ == '__main__':
    sys.exit(main())
