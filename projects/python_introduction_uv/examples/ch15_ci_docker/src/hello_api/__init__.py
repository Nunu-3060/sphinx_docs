"""Docker イメージと CI の例に使う、小さな Web API である。

エンドポイント:

* GET /health … 動作確認用。{"status": "ok"} を返す
* GET /hello/{name} … あいさつを返す

実行方法（このプロジェクトのフォルダーで実行する）::

    uv run hello-api

ブラウザーで http://127.0.0.1:8000/hello/uv を開くと結果を確認できる。
"""

import os

import uvicorn
from fastapi import FastAPI

app = FastAPI(title="hello-api")


@app.get("/health")
def health() -> dict[str, str]:
    """動作確認用のエンドポイントである。"""
    return {"status": "ok"}


@app.get("/hello/{name}")
def hello(name: str) -> dict[str, str]:
    """名前を受け取り、あいさつを返す。"""
    return {"message": f"Hello, {name}!"}


def main() -> None:
    """uvicorn で Web API を起動する。

    待ち受けるアドレスとポートは、環境変数 HOST と PORT で変更できる。
    Docker のコンテナ内では、外部から接続できるよう HOST=0.0.0.0 を指定する。
    """
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    uvicorn.run(app, host=host, port=port)
