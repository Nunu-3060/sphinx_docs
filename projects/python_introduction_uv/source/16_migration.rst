実践：既存プロジェクトの移行
============================

この章では、pip（``requirements.txt``）や Poetry で管理している既存のプロジェクトを、uv に移行する方法を説明する。

移行の考え方
------------

uv への移行は、次の 2 段階に分けて考えるとよい。

#. **pip 互換インターフェースで速くする**：``pip`` を ``uv pip`` に置き換えるだけで、手順を変えずにインストールを速くできる（:doc:`11_pip_interface`）。影響が小さいため、まず試すのに向いている。
#. **プロジェクトの機能に移行する**：``pyproject.toml`` と ``uv.lock`` で依存関係を管理する形に移行する。この章では主にこちらを説明する。

requirements.txt からの移行
---------------------------

次のようなプロジェクトを例にする。``requirements.txt`` に実行時の依存パッケージ、``requirements-dev.txt`` に開発用の依存パッケージが書かれている。

.. code-block:: text
   :linenos:
   :caption: requirements.txt

   requests>=2.31
   rich==15.0.0

.. code-block:: text
   :linenos:
   :caption: requirements-dev.txt

   -r requirements.txt
   pytest

手順 1：pyproject.toml を作る
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

既存のフォルダーで ``uv init --bare`` を実行し、``pyproject.toml`` だけを作る。``--bare`` を付けると、``main.py`` や ``README.md`` などは作られないため、既存のファイルと衝突しない。

.. code-block:: ps1con
   :linenos:

   PS> uv init --bare --python 3.14
   Initialized project `legacy`

手順 2：依存パッケージを取り込む
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``uv add -r`` で、``requirements.txt`` の内容を ``pyproject.toml`` に取り込む。

.. code-block:: ps1con
   :linenos:

   PS> uv add -r requirements.txt
   Using CPython 3.14.6 interpreter at: C:\Users\user\AppData\Local\Python\pythoncore-3.14-64\python.exe
   Creating virtual environment at: .venv
   Resolved 10 packages in 18ms
   Installed 9 packages in 1.96s
    + certifi==2026.11.20
    + charset-normalizer==3.5.3
    + idna==3.20
    + markdown-it-py==4.3.0
    + mdurl==0.1.2
    + pygments==2.21.0
    + requests==2.34.2
    + rich==15.0.0
    + urllib3==2.8.0

開発用の依存パッケージは ``--dev`` を付けて追加する。``requirements-dev.txt`` は先頭で ``requirements.txt`` を読み込んでいるため、ここでは開発用のパッケージだけを指定した。

.. code-block:: ps1con
   :linenos:

   PS> uv add --dev pytest
   Resolved 15 packages in 39ms
   Installed 5 packages in 474ms
    + colorama==0.4.6
    + iniconfig==2.3.1
    + packaging==26.4
    + pluggy==1.7.0
    + pytest==9.2.0

できあがった ``pyproject.toml`` は次のとおりである。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml

   [project]
   name = "legacy"
   version = "0.1.0"
   requires-python = ">=3.14"
   dependencies = [
       "requests>=2.31",
       "rich==15.0.0",
   ]

   [dependency-groups]
   dev = [
       "pytest>=9.2.0",
   ]

``requirements.txt`` のバージョンの条件は、そのまま引き継がれる。

手順 3：動作を確認して不要なファイルを削除する
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

.. code-block:: ps1con
   :linenos:

   PS> uv run app.py
   legacy app
   PS> uv run pytest

動作を確認できたら、``uv.lock`` と ``pyproject.toml`` をリポジトリに追加し、``requirements.txt`` と ``requirements-dev.txt`` を削除する。pip しか使えない環境のために ``requirements.txt`` が必要な場合は、削除せずに ``uv export`` で作り直す運用にする（:doc:`06_lock_and_sync`）。

すべてのバージョンを固定した requirements.txt の場合
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

``pip freeze`` や ``pip-compile`` で作った ``requirements.txt`` には、間接的な依存パッケージも含めて ``==`` で固定されたバージョンが並んでいる。これを ``uv add -r`` でそのまま取り込むと、間接的な依存パッケージまで ``pyproject.toml`` の ``dependencies`` に入ってしまう。

この場合は、直接の依存パッケージだけを書いたファイル（pip-tools の ``requirements.in`` など）を ``uv add -r`` で取り込み、固定されたバージョンは制約（``-c``）として指定する。

.. code-block:: ps1con
   :linenos:

   PS> uv add -r requirements.in -c requirements.txt
   Resolved 6 packages in 195ms
   Prepared 5 packages in 99ms
   Installed 5 packages in 213ms
    + certifi==2025.1.31
    + charset-normalizer==3.4.0
    + idna==3.10
    + requests==2.32.3
    + urllib3==2.3.0

この例の ``requirements.in`` には ``requests`` だけが書かれており、``requirements.txt`` には requests とその依存パッケージが古いバージョンで固定されている。``-c`` で指定したファイルのバージョンは、依存関係を解決するときの制約としてだけ使われる。``pyproject.toml`` の ``dependencies`` には ``"requests>=2.32.3"`` だけが書き込まれ、間接的な依存パッケージは書き込まれない。これにより、移行前とまったく同じバージョンで ``uv.lock`` を作れる。

Poetry からの移行
-----------------

Poetry のプロジェクトは、``pyproject.toml`` の ``[tool.poetry]`` に独自の形式で情報を書いている。uv で使うには、標準の ``[project]`` の形式に書き換える必要がある。

手で書き換えることもできるが、移行ツール migrate-to-uv を使うと手早い。migrate-to-uv は Astral 社ではなく、有志が開発しているツールである。Poetry のほか、Pipenv、pip-tools、pip の ``requirements.txt`` からの移行にも対応している。``uvx`` でインストールせずに実行できる。

次の Poetry のプロジェクトを例にする。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（移行前）

   [tool.poetry]
   name = "legacy-app"
   version = "1.2.0"
   description = "Poetry project"
   authors = ["Someone <someone@example.com>"]

   [tool.poetry.dependencies]
   python = "^3.12"
   requests = "^2.31"

   [tool.poetry.group.dev.dependencies]
   pytest = "^8.0"

   [build-system]
   requires = ["poetry-core"]
   build-backend = "poetry.core.masonry.api"

プロジェクトのフォルダーで migrate-to-uv を実行する。

.. code-block:: ps1con
   :linenos:

   PS> uvx migrate-to-uv
   Successfully migrated project from Poetry to uv!

``pyproject.toml`` は次のように書き換えられる。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（移行後）

   [project]
   name = "legacy-app"
   version = "1.2.0"
   description = "Poetry project"
   authors = [{ name = "Someone", email = "someone@example.com" }]
   requires-python = ">=3.12,<4"
   classifiers = [
       "Programming Language :: Python :: 3",
       "Programming Language :: Python :: 3.12",
       "Programming Language :: Python :: 3.13",
       "Programming Language :: Python :: 3.14",
   ]
   dependencies = ["requests>=2.31,<3"]

   [dependency-groups]
   dev = ["pytest>=8.0,<9"]

   [tool.uv]
   default-groups = "all"

   [build-system]
   requires = ["uv_build>=0.13.12,<0.14.0"]
   build-backend = "uv_build"

Poetry の ``^2.31`` は、``>=2.31,<3`` という標準の書き方に変換された。Poetry の依存グループは標準の ``[dependency-groups]`` に移り、Poetry と同じくすべてのグループを既定で入れるよう ``default-groups = "all"`` が設定された。ビルドバックエンドも ``uv_build`` に置き換えられている。``poetry.lock`` が残っている場合は、そのバージョンをできるだけ保って ``uv.lock`` が作られる。

移行後は、必ず差分を確認する。特に次の点に注意する。

* ``requires-python`` や依存パッケージの条件が意図どおりか
* ビルドバックエンドの変更によって、パッケージに含まれるファイルが変わっていないか（``uv build`` で作った wheel の中身を確認する）
* Poetry のプラグインやスクリプトなど、移行されない設定が無いか

移行時のチェックリスト
----------------------

.. list-table:: 移行時のチェックリスト
   :header-rows: 1
   :widths: 40 60

   * - 確認すること
     - 内容
   * - ``pyproject.toml`` の ``[project]``
     - 名前、バージョン、``requires-python``、依存パッケージが正しいか
   * - ``.python-version``
     - ``uv python pin`` で、開発に使うバージョンを固定したか
   * - ``uv.lock``
     - 作成され、リポジトリに追加されたか
   * - 動作確認
     - ``uv run`` でアプリケーションとテストが動くか
   * - 古いファイル
     - ``requirements.txt``、``poetry.lock``、``Pipfile`` など不要になったファイルを削除したか
   * - CI
     - ``pip install`` や ``poetry install`` を ``uv sync --locked`` に置き換えたか（:doc:`15_ci_container`）
   * - Dockerfile
     - uv を使う形に書き換えたか、少なくとも ``uv export`` の結果を使っているか
   * - ドキュメント
     - README などの環境構築の手順を、uv の手順に書き換えたか

チームへの導入
--------------

チームで uv に移行する場合は、次の点に気を付ける。

* **uv のバージョンをそろえる**：``pyproject.toml`` の ``[tool.uv]`` に ``required-version = ">=0.13.12"`` のように書くと、条件を満たさない uv で実行したときに、``error: Required uv version `>=0.13.12` does not match the running version ...`` のようなエラーになる。CI の uv のバージョンも合わせる。
* **環境構築の手順を短く示す**：「uv をインストールして ``uv sync`` を実行する」の 2 手順で済むことを README に書く。
* **段階的に移行する**：まず CI だけを ``uv pip`` に置き換えて速さを確かめ、次にプロジェクトの機能に移行する、という順に進めると、問題が起きたときに原因を切り分けやすい。
