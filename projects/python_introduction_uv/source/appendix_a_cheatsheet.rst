付録 A コマンド早見表
=====================

本書で扱った主なコマンドを用途別にまとめる。詳しい説明は、各表の右端の列に示した章を参照する。

Python の管理
-------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - コマンド
     - 意味
     - 参照
   * - ``uv python list``
     - 利用できる Python の一覧を表示する
     - :doc:`03_python_versions`
   * - ``uv python install 3.13``
     - Python をインストールする
     - :doc:`03_python_versions`
   * - ``uv python pin 3.13``
     - ``.python-version`` でバージョンを固定する
     - :doc:`03_python_versions`
   * - ``uv python find``
     - 使われる Python を表示する
     - :doc:`03_python_versions`
   * - ``uv python upgrade 3.13``
     - uv が管理する Python を最新のパッチバージョンにする
     - :doc:`03_python_versions`
   * - ``uv python uninstall 3.13``
     - uv が管理する Python を削除する
     - :doc:`03_python_versions`

プロジェクトの作成と依存関係
----------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - コマンド
     - 意味
     - 参照
   * - ``uv init``
     - プロジェクトを作る（``--no-package``、``--lib``、``--bare`` などで形式を選ぶ）
     - :doc:`04_create_project`
   * - ``uv add requests``
     - 依存パッケージを追加する
     - :doc:`05_dependencies`
   * - ``uv add --dev pytest``
     - 開発用の依存パッケージを追加する
     - :doc:`05_dependencies`
   * - ``uv add --group lint ruff``
     - 依存グループにパッケージを追加する
     - :doc:`05_dependencies`
   * - ``uv add --optional fast orjson``
     - オプションの依存関係を追加する
     - :doc:`05_dependencies`
   * - ``uv add -r requirements.txt``
     - ``requirements.txt`` から取り込む
     - :doc:`16_migration`
   * - ``uv remove requests``
     - 依存パッケージを削除する
     - :doc:`05_dependencies`
   * - ``uv tree``
     - 依存関係を木構造で表示する（``--outdated`` で古いものを確認する）
     - :doc:`05_dependencies`

ロックと同期
------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - コマンド
     - 意味
     - 参照
   * - ``uv lock``
     - ``uv.lock`` を更新する
     - :doc:`06_lock_and_sync`
   * - ``uv lock --check``
     - ``uv.lock`` が最新か確認する
     - :doc:`06_lock_and_sync`
   * - ``uv lock --upgrade``
     - すべての依存パッケージを更新する
     - :doc:`06_lock_and_sync`
   * - ``uv lock --upgrade-package rich``
     - 指定したパッケージだけを更新する
     - :doc:`06_lock_and_sync`
   * - ``uv sync``
     - ``.venv`` を ``uv.lock`` に一致させる
     - :doc:`06_lock_and_sync`
   * - ``uv sync --locked``
     - ``uv.lock`` が古ければエラーにする（CI 向け）
     - :doc:`06_lock_and_sync`
   * - ``uv sync --no-dev``
     - 開発用の依存パッケージを除いて同期する
     - :doc:`06_lock_and_sync`
   * - ``uv export -o requirements.txt``
     - ``requirements.txt`` 形式で出力する
     - :doc:`06_lock_and_sync`

実行
----

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - コマンド
     - 意味
     - 参照
   * - ``uv run main.py``
     - プロジェクトの環境でスクリプトを実行する
     - :doc:`07_run`
   * - ``uv run pytest``
     - プロジェクトの環境でコマンドを実行する
     - :doc:`07_run`
   * - ``uv run --with cowsay ...``
     - パッケージを一時的に追加して実行する
     - :doc:`07_run`
   * - ``uv init --script a.py``
     - インラインスクリプトメタデータ付きのスクリプトを作る
     - :doc:`08_scripts`
   * - ``uv add --script a.py httpx``
     - スクリプトに依存パッケージを追加する
     - :doc:`08_scripts`
   * - ``uv lock --script a.py``
     - スクリプトのロックファイルを作る
     - :doc:`08_scripts`
   * - ``uvx ruff``
     - ツールを一時的な環境で実行する
     - :doc:`09_tools`
   * - ``uv tool install ruff``
     - ツールをインストールする
     - :doc:`09_tools`

pip 互換インターフェース
------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - コマンド
     - 意味
     - 参照
   * - ``uv venv``
     - 仮想環境を作る
     - :doc:`11_pip_interface`
   * - ``uv pip install requests``
     - 仮想環境にパッケージを入れる
     - :doc:`11_pip_interface`
   * - ``uv pip compile requirements.in -o requirements.txt``
     - バージョンを固定した ``requirements.txt`` を作る
     - :doc:`11_pip_interface`
   * - ``uv pip sync requirements.txt``
     - 仮想環境を ``requirements.txt`` に一致させる
     - :doc:`11_pip_interface`

ビルド・ワークスペース・その他
------------------------------

.. list-table::
   :header-rows: 1
   :widths: 40 40 20

   * - コマンド
     - 意味
     - 参照
   * - ``uv build``
     - sdist と wheel を作る
     - :doc:`12_build_publish`
   * - ``uv version --bump patch``
     - バージョンを上げる
     - :doc:`12_build_publish`
   * - ``uv publish``
     - パッケージを公開する
     - :doc:`12_build_publish`
   * - ``uv workspace list``
     - ワークスペースのメンバーを表示する
     - :doc:`13_workspaces`
   * - ``uv cache clean`` / ``uv cache prune``
     - キャッシュを削除する
     - :doc:`14_configuration`
   * - ``uv auth login <ホスト>``
     - 認証情報を登録する
     - :doc:`14_configuration`
   * - ``uv format`` / ``uv check`` / ``uv audit``
     - 整形、型検査、脆弱性の検査（実験的）
     - :doc:`10_dev_tools`
   * - ``uv self update``
     - uv を更新する（スタンドアロンインストーラーで入れた場合）
     - :doc:`02_installation`

従来のツールとの対応
--------------------

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - 従来のツール
     - uv
   * - ``python -m venv .venv``
     - ``uv venv``
   * - ``pip install -r requirements.txt``
     - ``uv pip install -r requirements.txt``\ （プロジェクトでは ``uv sync``）
   * - ``pip-compile`` / ``pip-sync``
     - ``uv pip compile`` / ``uv pip sync``\ （プロジェクトでは ``uv lock`` / ``uv sync``）
   * - ``poetry add`` / ``poetry install`` / ``poetry run``
     - ``uv add`` / ``uv sync`` / ``uv run``
   * - ``pyenv install`` / ``pyenv local``
     - ``uv python install`` / ``uv python pin``
   * - ``pipx run`` / ``pipx install``
     - ``uvx`` / ``uv tool install``
   * - ``python -m build`` / ``twine upload``
     - ``uv build`` / ``uv publish``
