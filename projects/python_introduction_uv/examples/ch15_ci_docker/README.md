# ch15_ci_docker

「15 章 実践：CI とコンテナ」のサンプルである。FastAPI で作った小さな Web API を、Docker イメージにし、GitHub Actions で検査する。

* `src/hello_api/__init__.py`：Web API の本体
* `tests/test_api.py`：テスト
* `Dockerfile`、`.dockerignore`：Docker イメージの作成
* `.github/workflows/ci.yml`：GitHub Actions の設定

## 手元での実行

```powershell
uv run hello-api      # http://127.0.0.1:8000/hello/uv を開く
uv run pytest
```

## Docker での実行

Docker Desktop を起動してから実行する。

```powershell
docker build -t hello-api .
docker run --rm -p 8000:8000 hello-api
```
