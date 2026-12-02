付録 C サンプルコード一覧
=========================

本書で使ったサンプルコードの一覧である。すべてのファイルは、:download:`examples.zip <_static/downloads/examples.zip>` からまとめてダウンロードできる。展開すると、``examples`` フォルダーの中に、章ごとのフォルダーが入っている。各ファイルは、下の表のリンクから個別にダウンロードすることもできる。

サンプルコードの使い方
----------------------

各サンプルは、独立した uv のプロジェクトである（``ch08_script`` を除く）。フォルダーに移動して ``uv run`` を実行すれば、必要な Python と依存パッケージが自動で用意される。

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch05_wordcount
   PS> uv run wordcount sample.txt

各サンプルには、``uv.lock`` と、実行方法を書いた ``README.md`` が含まれている。仮想環境（``.venv``）とビルド結果（``dist``）は含まれていない。

章ごとのサンプル
----------------

.. list-table:: サンプルコードの一覧
   :header-rows: 1
   :widths: 25 45 30

   * - フォルダー
     - 内容
     - 章
   * - ``ch04_hello_app``
     - ``uv init --no-package`` で作った最小のアプリケーション
     - :doc:`04_create_project`
   * - ``ch05_wordcount``
     - 単語を数えるコマンド。rich を使い、開発用の依存グループに pytest、mypy、ruff を持つ
     - :doc:`05_dependencies`、:doc:`07_run`、:doc:`10_dev_tools`
   * - ``ch08_script``
     - インラインスクリプトメタデータ付きの単体スクリプトと、そのロックファイル
     - :doc:`08_scripts`
   * - ``ch12_slugkit``
     - ``uv init --lib`` で作ったライブラリ
     - :doc:`12_build_publish`
   * - ``ch13_workspace``
     - アプリケーションとライブラリからなるワークスペース
     - :doc:`13_workspaces`
   * - ``ch15_ci_docker``
     - FastAPI の Web API と、Dockerfile、GitHub Actions の設定
     - :doc:`15_ci_container`

ファイルの一覧
--------------

ch04_hello_app
^^^^^^^^^^^^^^

* :download:`pyproject.toml <../examples/ch04_hello_app/pyproject.toml>`
* :download:`uv.lock <../examples/ch04_hello_app/uv.lock>`
* :download:`.python-version <../examples/ch04_hello_app/.python-version>`
* :download:`main.py <../examples/ch04_hello_app/main.py>`
* :download:`README.md <../examples/ch04_hello_app/README.md>`

ch05_wordcount
^^^^^^^^^^^^^^

* :download:`pyproject.toml <../examples/ch05_wordcount/pyproject.toml>`
* :download:`uv.lock <../examples/ch05_wordcount/uv.lock>`
* :download:`.python-version <../examples/ch05_wordcount/.python-version>`
* :download:`src/wordcount/__init__.py <../examples/ch05_wordcount/src/wordcount/__init__.py>`
* :download:`src/wordcount/core.py <../examples/ch05_wordcount/src/wordcount/core.py>`
* :download:`tests/test_core.py <../examples/ch05_wordcount/tests/test_core.py>`
* :download:`sample.txt <../examples/ch05_wordcount/sample.txt>`
* :download:`README.md <../examples/ch05_wordcount/README.md>`

ch08_script
^^^^^^^^^^^

* :download:`pypi_latest.py <../examples/ch08_script/pypi_latest.py>`
* :download:`pypi_latest.py.lock <../examples/ch08_script/pypi_latest.py.lock>`
* :download:`README.md <../examples/ch08_script/README.md>`

ch12_slugkit
^^^^^^^^^^^^

* :download:`pyproject.toml <../examples/ch12_slugkit/pyproject.toml>`
* :download:`uv.lock <../examples/ch12_slugkit/uv.lock>`
* :download:`.python-version <../examples/ch12_slugkit/.python-version>`
* :download:`src/slugkit/__init__.py <../examples/ch12_slugkit/src/slugkit/__init__.py>`
* :download:`src/slugkit/py.typed <../examples/ch12_slugkit/src/slugkit/py.typed>`
* :download:`README.md <../examples/ch12_slugkit/README.md>`

ch13_workspace
^^^^^^^^^^^^^^

* :download:`pyproject.toml <../examples/ch13_workspace/pyproject.toml>`
* :download:`uv.lock <../examples/ch13_workspace/uv.lock>`
* :download:`.python-version <../examples/ch13_workspace/.python-version>`
* :download:`src/todo_app/__init__.py <../examples/ch13_workspace/src/todo_app/__init__.py>`
* :download:`packages/todo-core/pyproject.toml <../examples/ch13_workspace/packages/todo-core/pyproject.toml>`
* :download:`packages/todo-core/src/todo_core/__init__.py <../examples/ch13_workspace/packages/todo-core/src/todo_core/__init__.py>`
* :download:`packages/todo-core/src/todo_core/py.typed <../examples/ch13_workspace/packages/todo-core/src/todo_core/py.typed>`
* :download:`packages/todo-core/README.md <../examples/ch13_workspace/packages/todo-core/README.md>`
* :download:`README.md <../examples/ch13_workspace/README.md>`

ch15_ci_docker
^^^^^^^^^^^^^^

* :download:`pyproject.toml <../examples/ch15_ci_docker/pyproject.toml>`
* :download:`uv.lock <../examples/ch15_ci_docker/uv.lock>`
* :download:`.python-version <../examples/ch15_ci_docker/.python-version>`
* :download:`src/hello_api/__init__.py <../examples/ch15_ci_docker/src/hello_api/__init__.py>`
* :download:`tests/test_api.py <../examples/ch15_ci_docker/tests/test_api.py>`
* :download:`Dockerfile <../examples/ch15_ci_docker/Dockerfile>`
* :download:`.dockerignore <../examples/ch15_ci_docker/.dockerignore>`
* :download:`.github/workflows/ci.yml <../examples/ch15_ci_docker/.github/workflows/ci.yml>`
* :download:`README.md <../examples/ch15_ci_docker/README.md>`

共通の設定ファイル
^^^^^^^^^^^^^^^^^^

* :download:`setup.cfg <../examples/setup.cfg>`
* :download:`.gitignore <../examples/.gitignore>`

サンプルコードの検査
--------------------

すべての Python のサンプルコードは、flake8 と mypy（``strict = True``）で検査し、違反が無いことを確認した。設定は ``examples/setup.cfg`` に共通の設定として置いている。

.. literalinclude:: ../examples/setup.cfg
   :language: ini
   :linenos:
   :caption: examples/setup.cfg

flake8 と mypy は、カレントフォルダーから親フォルダーへ向かって設定ファイルを探すため、各サンプルのフォルダーで実行してもこの設定が使われる。mypy はサンプルの依存パッケージ（rich、fastapi など）の型情報を読むため、各サンプルの環境で実行する。

.. code-block:: ps1con
   :linenos:

   PS> cd examples
   PS> uvx flake8
   PS> cd ch05_wordcount
   PS> uv run --with mypy mypy src tests

``uv run --with mypy`` は、サンプルの開発用の依存グループに mypy が無くても、一時的に mypy を加えて実行する方法である（:doc:`07_run`）。
