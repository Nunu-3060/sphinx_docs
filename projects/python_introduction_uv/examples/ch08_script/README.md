# ch08_script

「8 章 単体スクリプトの実行」のサンプルである。
インラインスクリプトメタデータ（PEP 723）で依存パッケージ（httpx、rich）を宣言した単体のスクリプトである。
プロジェクト（pyproject.toml）は不要である。

* `pypi_latest.py`：スクリプト本体
* `pypi_latest.py.lock`：`uv lock --script pypi_latest.py` で作成したロックファイル

## 実行方法

```powershell
uv run pypi_latest.py               # 既定のパッケージ（uv, ruff, httpx, rich）を調べる
uv run pypi_latest.py requests numpy
```

実行には PyPI へのネットワーク接続が必要である。
