# ch13_workspace

「13 章 ワークスペース」のサンプルである。1 つのリポジトリで 2 つのパッケージを管理する。

```text
ch13_workspace/
├── pyproject.toml          … ルート（todo-app）。[tool.uv.workspace] でメンバーを指定する
├── uv.lock                 … ワークスペース全体で 1 つのロックファイル
├── src/todo_app/           … アプリケーション
└── packages/todo-core/     … メンバー（ライブラリ）
    ├── pyproject.toml
    └── src/todo_core/
```

## 実行方法

```powershell
uv run todo-app                     # ルートのアプリケーションを実行する
uv workspace list                   # メンバーの一覧を表示する
uv tree                             # パッケージ間の依存関係を表示する
uv build --all-packages             # すべてのパッケージをビルドする
```
