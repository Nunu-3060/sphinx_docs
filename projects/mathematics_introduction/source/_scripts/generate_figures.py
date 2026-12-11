"""本文で使う図を生成する.

conf.py からビルド開始時に呼び出される。単独で実行することもできる。

    python generate_figures.py                 # 古くなった図だけを作り直す
    python generate_figures.py --only ch10     # 名前が ch10 で始まるものだけ
    python generate_figures.py --force         # すべて作り直す

生成するものは次の 2 種類である。

1. 本文の説明用の図
   figures/chNN.py の FIGURES (出力名 → 図を返す関数) に登録した図を images/<出力名>.png に保存する。
2. サンプルコード (examples) の実行結果の図
   ``--save`` を受け付けるサンプルを ``python <サンプル> --save`` で実行し、images/examples/<サンプル名>.png に保存する。

どちらも、出力ファイルが生成元より新しければ作り直さない。
"""

import argparse
import importlib
import os
import subprocess
import sys
from collections.abc import Callable, Sequence
from pathlib import Path

import matplotlib

matplotlib.use('Agg')

import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

SCRIPT = Path(__file__).resolve()
FIGURES_DIR = SCRIPT.parent / 'figures'
SOURCE_DIR = SCRIPT.parent.parent
EXAMPLES_DIR = SOURCE_DIR.parent / 'examples'
DPI = 100


def is_fresh(output: Path, sources: Sequence[Path]) -> bool:
    """出力ファイルがすべての生成元より新しければ True を返す."""
    if not output.exists():
        return False
    newest = max(path.stat().st_mtime for path in sources)
    return output.stat().st_mtime > newest


def selected(name: str, only: Sequence[str]) -> bool:
    """--only の指定に名前が当てはまるかを返す (指定が無ければ常に True)."""
    return not only or any(name.startswith(prefix) for prefix in only)


def generate_text_figures(out_dir: Path, only: Sequence[str], force: bool) -> None:
    """figures/chNN.py に登録された本文用の図を生成する."""
    sys.path.insert(0, str(SCRIPT.parent))
    common = FIGURES_DIR / 'common.py'
    for module_path in sorted(FIGURES_DIR.glob('ch*.py')):
        module = importlib.import_module(f'figures.{module_path.stem}')
        figures: dict[str, Callable[[], Figure]] = getattr(module, 'FIGURES', {})
        for name, draw in figures.items():
            if not selected(name, only):
                continue
            output = out_dir / f'{name}.png'
            if not force and is_fresh(output, [module_path, common, SCRIPT]):
                continue
            print(f'generate_figures: {output.name}')
            fig = draw()
            fig.savefig(output, dpi=DPI)
            plt.close(fig)


def generate_example_figures(out_dir: Path, only: Sequence[str], force: bool) -> None:
    """--save を受け付けるサンプルを実行し、結果の図を生成する."""
    out_dir.mkdir(parents=True, exist_ok=True)
    common = EXAMPLES_DIR / 'plot_utils.py'
    env = dict(os.environ, MPLBACKEND='Agg', PYTHONIOENCODING='utf-8')
    for script in sorted(EXAMPLES_DIR.glob('ch*.py')):
        if not selected(script.stem, only) or '--save' not in script.read_text(encoding='utf-8'):
            continue
        output = out_dir / f'{script.stem}.png'
        if not force and is_fresh(output, [script, common]):
            continue
        print(f'generate_figures: examples/{output.name}')
        subprocess.run([sys.executable, str(script), '--save'], cwd=out_dir, env=env, check=True,
                       stdout=subprocess.DEVNULL)


def main(out_dir: Path, only: Sequence[str] = (), force: bool = False) -> None:
    """本文用の図とサンプルの実行結果の図を out_dir に生成する."""
    out_dir.mkdir(parents=True, exist_ok=True)
    generate_text_figures(out_dir, only, force)
    generate_example_figures(out_dir / 'examples', only, force)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='本文で使う図を生成する')
    parser.add_argument('--only', nargs='*', default=[], help='名前がこれで始まる図だけを生成する')
    parser.add_argument('--force', action='store_true', help='新しい図も作り直す')
    args = parser.parse_args()
    main(SOURCE_DIR / 'images', args.only, args.force)
