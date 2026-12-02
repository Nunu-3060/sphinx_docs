実践：CI とコンテナ
===================

uv の速さと再現性は、CI（継続的インテグレーション）やコンテナで特に役立つ。この章では、GitHub Actions と Docker で uv を使う方法を、サンプルコード ``examples/ch15_ci_docker`` を使って説明する。

サンプルの Web API
------------------

``examples/ch15_ci_docker`` は、FastAPI で作った小さな Web API である。``uv init --package`` で作成し、fastapi と uvicorn を依存パッケージに、pytest、httpx2、mypy を開発用の依存グループに追加した。

.. literalinclude:: ../examples/ch15_ci_docker/src/hello_api/__init__.py
   :language: python
   :linenos:
   :caption: examples/ch15_ci_docker/src/hello_api/__init__.py

.. literalinclude:: ../examples/ch15_ci_docker/pyproject.toml
   :language: toml
   :linenos:
   :caption: examples/ch15_ci_docker/pyproject.toml

手元では、次のように起動とテストができる。

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch15_ci_docker
   PS> uv run hello-api
   PS> uv run pytest

``uv run hello-api`` で起動した後、ブラウザーで ``http://127.0.0.1:8000/hello/uv`` を開くと、``{"message":"Hello, uv!"}`` が表示される。終了するには Ctrl+C を押す。

CI と本番環境での基本方針
-------------------------

CI やコンテナで uv を使う場合は、次の 3 点を守る。

* **uv のバージョンを固定する**：uv は更新が速いため、バージョンが変わると出力や挙動が変わることがある。手元と同じバージョンに固定する。
* **--locked を使う**：``uv sync --locked`` で、``uv.lock`` が ``pyproject.toml`` と合っていない場合にエラーにする。``uv.lock`` の更新忘れを検出でき、CI がロックファイルを勝手に書き換えることもない（:doc:`06_lock_and_sync`）。
* **キャッシュを活用する**：ダウンロードしたパッケージを CI のキャッシュや Docker のキャッシュに残し、2 回目以降の実行を速くする。

GitHub Actions
--------------

GitHub Actions では、公式のアクション ``astral-sh/setup-uv`` で uv をインストールする。サンプルのワークフローを示す。

.. literalinclude:: ../examples/ch15_ci_docker/.github/workflows/ci.yml
   :language: yaml
   :linenos:
   :caption: examples/ch15_ci_docker/.github/workflows/ci.yml

ワークフローのファイルは、実際にはリポジトリの直下の ``.github/workflows/`` フォルダーに置く。サンプルでは、説明のためにプロジェクトのフォルダーの中に置いている。

``test`` ジョブ（11～37 行目）の各ステップの内容は次のとおりである。

.. list-table:: test ジョブのステップ
   :header-rows: 1
   :widths: 30 70

   * - ステップ
     - 内容
   * - Check out the repository
     - リポジトリの内容を取得する
   * - Install uv
     - ``astral-sh/setup-uv`` で uv をインストールする。``version`` で uv のバージョンを固定し、``enable-cache`` で uv のキャッシュを GitHub Actions のキャッシュに保存する
   * - Install Python
     - ``uv python install`` で、``.python-version`` に書かれたバージョンの Python を入れる
   * - Install the project
     - ``uv sync --locked`` で、依存パッケージと開発用のツールを入れる
   * - Run tests / Run type checks
     - ``uv run`` でテストと型検査を行う

``strategy.matrix`` で、Ubuntu と Windows の両方でテストしている。``uv.lock`` はすべての OS に対応しているため、どちらでも同じロックファイルを使える。

setup-uv の主な入力を示す。

.. list-table:: astral-sh/setup-uv の主な入力
   :header-rows: 1
   :widths: 30 70

   * - 入力
     - 意味
   * - ``version``
     - インストールする uv のバージョン。省略すると、``pyproject.toml`` などに書かれた uv の必要バージョンか、最新版を使う
   * - ``enable-cache``
     - uv のキャッシュを GitHub Actions のキャッシュに保存する。既定値は ``auto``\ （GitHub が用意するランナーでは有効）
   * - ``python-version``
     - 使う Python のバージョン（環境変数 ``UV_PYTHON`` に設定される）。複数のバージョンでテストする場合に、matrix と組み合わせて使う
   * - ``activate-environment``
     - 仮想環境を作って有効化し、以降のステップで ``uv run`` なしでコマンドを使えるようにする

.. note::

   執筆時点では、``astral-sh/setup-uv`` の最新版は v10.4.1、``actions/checkout`` の最新版は v7.0.1 である。サンプルでは ``@v10`` のようにメジャーバージョンで指定した。供給網攻撃への対策として、``@`` の後ろをコミットのハッシュ値にして完全に固定する方法もある。

``docker`` ジョブ（39～55 行目）は、``test`` ジョブが成功した後に、Docker のイメージを作って起動し、API が応答するかを確認する。Docker のイメージについては次の節で説明する。

Docker
------

uv は Docker のイメージを公式に提供している。

.. list-table:: uv の公式イメージの例
   :header-rows: 1
   :widths: 50 50

   * - イメージ
     - 内容
   * - ``ghcr.io/astral-sh/uv:0.13.12``
     - uv の実行ファイルだけを含む最小のイメージ。他のイメージに uv をコピーするために使う
   * - ``ghcr.io/astral-sh/uv:0.13.12-python3.14-trixie-slim``
     - Debian（trixie）の slim イメージに、Python 3.14 と uv を入れたもの

Dockerfile
^^^^^^^^^^

サンプルの Dockerfile は、2 段階（マルチステージ）で構成している（:numref:`fig-docker-stages`）。

.. _fig-docker-stages:

.. graphviz::
   :caption: マルチステージビルドの構成
   :align: center

   digraph stages {
       rankdir=LR;
       node [shape=box, style="rounded,filled", fontsize=11];
       edge [fontsize=10, color="#666666"];

       subgraph cluster_builder {
           label="builder ステージ\nuv:0.13.12-python3.14-trixie-slim";
           fontsize=11;
           style="rounded,dashed";
           deps [label="1. 依存パッケージを入れる\nuv sync --no-install-project", fillcolor="#fef7e0"];
           app [label="2. アプリケーションを入れる\nuv sync", fillcolor="#fef7e0"];
           deps -> app;
       }

       subgraph cluster_runtime {
           label="実行用ステージ\npython:3.14-slim-trixie";
           fontsize=11;
           style="rounded";
           venv [label="/app/.venv\n（uv は含まない）", fillcolor="#e6f4ea"];
       }

       app -> venv [label="/app/.venv\nだけをコピー"];
   }

.. literalinclude:: ../examples/ch15_ci_docker/Dockerfile
   :language: dockerfile
   :linenos:
   :caption: examples/ch15_ci_docker/Dockerfile

ポイントは次のとおりである。

* **依存パッケージを先に入れる（28～31 行目）**：``uv.lock`` と ``pyproject.toml`` だけをマウントして、依存パッケージを入れる。アプリケーションのソースコードを変更しても、``uv.lock`` が変わらない限りこの層はキャッシュが再利用されるため、再ビルドが速い。
* **キャッシュマウント**\ （``--mount=type=cache``）：uv のキャッシュを Docker のビルドキャッシュに保存する。依存パッケージを変更した場合も、変更していないパッケージは再ダウンロードしない。
* **--locked**：``uv.lock`` と合っていなければビルドを失敗させる。
* **--no-editable**：アプリケーションを編集可能な形ではなく、``.venv`` の中にコピーして入れる。ソースコードが無くても ``.venv`` だけで動くため、実行用ステージには ``.venv`` だけをコピーすればよい。
* **実行用ステージに uv を含めない**：実行に uv は不要なので、Python の公式イメージに ``.venv`` だけをコピーする。イメージが小さくなり、攻撃の対象となるものも減る。
* **同じ Python を使う**：``.venv`` は作ったときの Python のパスを記録しているため、builder と実行用ステージで、Python のバージョンと置き場所（``/usr/local/bin/python3.14``）をそろえる必要がある。
* **root 以外のユーザーで実行する（43～46 行目）**：コンテナが乗っ取られた場合の被害を小さくする。

.dockerignore
^^^^^^^^^^^^^

手元の ``.venv`` は Windows 用であり、Linux のコンテナでは使えない。``COPY . /app`` で ``.venv`` がイメージに入らないよう、``.dockerignore`` で除外する。

.. literalinclude:: ../examples/ch15_ci_docker/.dockerignore
   :language: text
   :linenos:
   :caption: examples/ch15_ci_docker/.dockerignore

Docker Desktop での確認
^^^^^^^^^^^^^^^^^^^^^^^

Docker Desktop を起動してから、プロジェクトのフォルダーでイメージを作る。

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch15_ci_docker
   PS> docker build -t hello-api .
   PS> docker images hello-api --format "{{.Repository}} {{.Size}}"
   hello-api 204MB

``docker build`` の出力は長いため省略した。ビルドの途中で、``uv sync`` の出力（``Installed ... packages``、``Bytecode compiled ... files`` など）が表示される。

コンテナを起動し、PowerShell の ``Invoke-RestMethod`` で API を呼び出す。

.. code-block:: ps1con
   :linenos:

   PS> docker run --detach --rm --name hello-api -p 8000:8000 hello-api
   PS> Invoke-RestMethod http://127.0.0.1:8000/health | ConvertTo-Json -Compress
   {"status":"ok"}
   PS> Invoke-RestMethod http://127.0.0.1:8000/hello/uv | ConvertTo-Json -Compress
   {"message":"Hello, uv!"}
   PS> docker exec hello-api whoami
   app
   PS> docker stop hello-api

API が応答し、コンテナの中のプロセスが ``app`` ユーザーで動いていることを確認できた。

.. note::

   Docker Desktop が起動していない状態で ``docker`` コマンドを実行すると、``failed to connect to the docker API`` というエラーになる。タスクトレイに Docker のアイコンが表示され、起動が完了してから実行する。
