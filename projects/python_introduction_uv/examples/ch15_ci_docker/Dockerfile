# hello-api の Docker イメージを作る Dockerfile である。
#
# 作成と実行（このフォルダーで実行する）:
#   docker build -t hello-api .
#   docker run --rm -p 8000:8000 hello-api
#
# 2 段階（マルチステージ）で構成する。
#   1. builder: uv を使って /app/.venv に依存パッケージとアプリケーションを入れる
#   2. 実行用: uv を含まない Python のイメージに /app/.venv だけをコピーする

# ---- 1. builder ステージ ----------------------------------------------------
# uv と Python 3.14 が入った公式イメージ。uv のバージョンを固定する
FROM ghcr.io/astral-sh/uv:0.13.12-python3.14-trixie-slim AS builder

# UV_COMPILE_BYTECODE: インストール時に .pyc を作り、起動を速くする
# UV_LINK_MODE: キャッシュのマウントとは別のファイルシステムになるため、コピーでインストールする
# UV_PYTHON_DOWNLOADS: イメージ内の Python を使い、uv に Python をダウンロードさせない
# UV_NO_DEV: 開発用の依存グループ（dev）を入れない
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=0 \
    UV_NO_DEV=1

WORKDIR /app

# 依存パッケージだけを先に入れる。
# uv.lock と pyproject.toml が変わらない限り、この層はキャッシュが再利用される
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-editable

# アプリケーションのソースをコピーし、アプリケーション自体を入れる。
# --no-editable により、ソースへの参照ではなく .venv 内にコピーして入れる
COPY . /app
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-editable

# ---- 2. 実行用ステージ ------------------------------------------------------
# builder と同じ Debian（trixie）・同じ Python のバージョンのイメージを使う
FROM python:3.14-slim-trixie

# root 以外のユーザーで実行する
RUN useradd --create-home --uid 1000 app
COPY --from=builder --chown=app:app /app/.venv /app/.venv
USER app

# .venv の bin を PATH の先頭に置き、仮想環境の python とコマンドを使う
ENV PATH="/app/.venv/bin:$PATH" \
    HOST=0.0.0.0 \
    PORT=8000
EXPOSE 8000

CMD ["hello-api"]
