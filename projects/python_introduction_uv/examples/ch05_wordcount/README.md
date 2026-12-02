# ch05_wordcount

「5 章 依存関係の管理」「6 章 ロックファイルと同期」「7 章 コマンドの実行」「10 章 開発ツールとの連携」のサンプルである。
テキストファイルの単語の出現回数を数え、rich で表にして表示する。

* 実行時の依存パッケージ：rich
* 開発用の依存グループ（dev）：pytest、mypy、ruff

## 実行方法

```powershell
uv sync                         # .venv を uv.lock に合わせる（uv run でも自動で行われる）
uv run wordcount sample.txt     # コマンドを実行する
uv run wordcount sample.txt --limit 5
uv run pytest                   # テストを実行する
uv run mypy src tests           # 型検査を行う
uv run ruff check               # リンターを実行する
```
