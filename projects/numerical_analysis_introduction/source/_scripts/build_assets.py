"""本文で使う図・動画・サンプルの実行結果を生成する.

conf.py から別プロセスとして呼び出される。次のものを source/_generated に書き出す。

* source/_scripts/fig_*.py: create_figure() が返す図を images/<名前>.svg（FORMAT = "png" なら .png）に保存する。
* source/_scripts/anim_*.py: create_animation(path) で videos/<名前>.mp4 を書き出す。
* examples/<フォルダ>/*.py: 実行して標準出力を outputs/<名前>.txt に保存する。

生成物は入力ファイルのハッシュでキャッシュし、入力が変わらなければ作り直さない。
環境変数 NA_ONLY に章の接頭辞（例: "ch04,ch05"）を指定すると、その章の分だけを生成する。
"""

from __future__ import annotations

import hashlib
import importlib.util
import os
import subprocess
import sys
import time
from collections.abc import Callable, Iterable
from concurrent.futures import Future, ProcessPoolExecutor
from pathlib import Path
from types import ModuleType

SCRIPTS = Path(__file__).resolve().parent
SOURCE = SCRIPTS.parent
ROOT = SOURCE.parent
EXAMPLES = ROOT / "examples"
GENERATED = SOURCE / "_generated"
IMAGES = GENERATED / "images"
VIDEOS = GENERATED / "videos"
OUTPUTS = GENERATED / "outputs"
STAMPS = GENERATED / "stamps"  # 生成物ごとの入力のハッシュ（キャッシュの判定に使う）
RUNS = ROOT / "build" / "example_runs"  # サンプルを実行する作業フォルダ（PNG などが書き出される）

EXAMPLE_TIMEOUT = 600  # サンプル 1 本あたりの実行時間の上限（秒）


def _digest(paths: Iterable[Path]) -> str:
    """ファイルの内容からハッシュ値を計算する."""
    sha = hashlib.sha256()
    for path in sorted(paths):
        sha.update(path.name.encode("utf-8"))
        sha.update(path.read_bytes())
    return sha.hexdigest()


def _stamp_path(output: Path) -> Path:
    """生成物のハッシュを記録するファイルのパスを返す."""
    return STAMPS / f"{output.parent.name}__{output.name}.hash"


def _is_fresh(output: Path, digest: str) -> bool:
    """生成物が存在し、入力のハッシュが前回と同じなら True を返す."""
    stamp = _stamp_path(output)
    return output.exists() and stamp.exists() and stamp.read_text(encoding="utf-8") == digest


def _stamp(output: Path, digest: str) -> None:
    """生成物の入力のハッシュを記録する."""
    _stamp_path(output).write_text(digest, encoding="utf-8")


def _chapter_dirs(prefix: str) -> list[Path]:
    """章の接頭辞（例: "ch04"）に対応するサンプルのフォルダを返す."""
    return sorted(p for p in EXAMPLES.glob(f"{prefix}_*") if p.is_dir())


def _script_inputs(script: Path) -> list[Path]:
    """図・動画のスクリプトの生成物に影響する入力ファイルを返す."""
    prefix = script.stem.split("_")[1]  # fig_ch04_xxx -> ch04
    inputs = [script, SCRIPTS / "fig_common.py"]
    for folder in _chapter_dirs(prefix):
        inputs.extend(folder.glob("*.py"))
    return inputs


def _load_module(path: Path) -> ModuleType:
    """Python のファイルをモジュールとして読み込む."""
    spec = importlib.util.spec_from_file_location(path.stem, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[path.stem] = module
    spec.loader.exec_module(module)
    return module


def _prepare_worker() -> None:
    """図を生成するプロセスの初期設定（描画の設定と import の検索パス）."""
    import matplotlib

    matplotlib.use("Agg")
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(SCRIPTS))
    for folder in sorted(EXAMPLES.iterdir()):
        if folder.is_dir():
            sys.path.append(str(folder))
    import fig_common

    fig_common.setup_style()


def _make_figure(script: Path, digest: str) -> str:
    """図のスクリプトを実行して画像を保存する."""
    import matplotlib.pyplot as plt

    _prepare_worker()
    module = _load_module(script)
    fmt = getattr(module, "FORMAT", "svg")
    output = IMAGES / f"{script.stem}.{fmt}"
    fig = module.create_figure()
    fig.savefig(output, bbox_inches="tight", metadata={"Date": None} if fmt == "svg" else None)
    plt.close(fig)
    _stamp(output, digest)
    return output.name


def _make_video(script: Path, digest: str) -> str:
    """動画のスクリプトを実行して mp4 を保存する."""
    _prepare_worker()
    module = _load_module(script)
    output = VIDEOS / f"{script.stem}.mp4"
    module.create_animation(output)
    _stamp(output, digest)
    return output.name


def _run_example(example: Path, digest: str) -> str:
    """サンプルを実行し、標準出力を保存する."""
    output = OUTPUTS / f"{example.stem}.txt"
    workdir = RUNS / example.parent.name
    workdir.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, MPLBACKEND="Agg", PYTHONIOENCODING="utf-8", PYTHONDONTWRITEBYTECODE="1")
    result = subprocess.run(
        [sys.executable, str(example)],
        cwd=workdir,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=EXAMPLE_TIMEOUT,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(f"{example} の実行に失敗した。\n{result.stderr}")
    # 改行コードを LF にそろえ、末尾の空白を除いて保存する
    text = "\n".join(line.rstrip() for line in result.stdout.splitlines()) + "\n"
    output.write_text(text, encoding="utf-8", newline="\n")
    _stamp(output, digest)
    return output.name


def _selected(name: str, only: list[str]) -> bool:
    """NA_ONLY の指定に該当するかを返す（指定が無ければすべて対象）."""
    if not only:
        return True
    return any(f"_{prefix}_" in f"_{name}_" or name.startswith(prefix) for prefix in only)


def _collect_tasks(only: list[str]) -> list[tuple[Callable[[Path, str], str], Path, str]]:
    """生成が必要な作業の一覧を作る."""
    tasks: list[tuple[Callable[[Path, str], str], Path, str]] = []
    for script in sorted(SCRIPTS.glob("fig_ch*.py")):
        if not _selected(script.stem, only):
            continue
        digest = _digest(_script_inputs(script))
        fmt = "png" if 'FORMAT = "png"' in script.read_text(encoding="utf-8") else "svg"
        if not _is_fresh(IMAGES / f"{script.stem}.{fmt}", digest):
            tasks.append((_make_figure, script, digest))
    for script in sorted(SCRIPTS.glob("anim_ch*.py")):
        if not _selected(script.stem, only):
            continue
        digest = _digest(_script_inputs(script))
        if not _is_fresh(VIDEOS / f"{script.stem}.mp4", digest):
            tasks.append((_make_video, script, digest))
    for folder in sorted(p for p in EXAMPLES.iterdir() if p.is_dir() and not p.name.startswith(".")):
        is_exercise = folder.name == "exercises"
        if not is_exercise and not _selected(folder.name, only):
            continue
        for example in sorted(folder.glob("*.py")):
            if "__main__" not in example.read_text(encoding="utf-8"):
                continue  # 他のサンプルから読み込まれるだけのモジュール
            if is_exercise:
                # 確認問題の解答（exNN_*.py）は単独で動くので、そのファイルだけで判定する
                if not _selected("ch" + example.stem[2:4], only):
                    continue
                digest = _digest([example])
            else:
                digest = _digest(folder.glob("*.py"))
            if not _is_fresh(OUTPUTS / f"{example.stem}.txt", digest):
                tasks.append((_run_example, example, digest))
    return tasks


def main() -> int:
    """生成が必要な図・動画・実行結果を並列に生成する."""
    for folder in (IMAGES, VIDEOS, OUTPUTS, STAMPS):
        folder.mkdir(parents=True, exist_ok=True)
    only = [s.strip() for s in os.environ.get("NA_ONLY", "").split(",") if s.strip()]
    tasks = _collect_tasks(only)
    if not tasks:
        print("build_assets: すべての生成物は最新である。")
        return 0
    start = time.perf_counter()
    workers = max(1, min(len(tasks), (os.cpu_count() or 2) - 1, 12))
    failed = 0
    with ProcessPoolExecutor(max_workers=workers) as pool:
        futures: list[tuple[Path, Future[str]]] = [
            (path, pool.submit(func, path, digest)) for func, path, digest in tasks
        ]
        for path, future in futures:
            try:
                print(f"build_assets: {future.result()}")
            except Exception as error:  # noqa: BLE001  失敗を集計して最後に報告する
                failed += 1
                print(f"build_assets: エラー: {path.name}: {error}", file=sys.stderr)
    elapsed = time.perf_counter() - start
    print(f"build_assets: {len(tasks)} 件を {elapsed:.1f} 秒で処理した（失敗 {failed} 件）。")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
