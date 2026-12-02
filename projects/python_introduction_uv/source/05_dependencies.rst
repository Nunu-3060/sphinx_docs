依存関係の管理
==============

この章では、プロジェクトに依存パッケージを追加・削除する方法と、依存パッケージの種類（通常の依存パッケージ、開発用の依存グループ、オプションの依存関係）を説明する。

依存パッケージの追加
--------------------

依存パッケージは ``uv add`` で追加する。前の章で作った ``hello`` プロジェクトに、HTTP ライブラリの requests を追加してみる。

.. code-block:: ps1con
   :linenos:

   PS> uv add requests
   Resolved 6 packages in 282ms
   Installed 5 packages in 254ms
    + certifi==2026.11.20
    + charset-normalizer==3.5.3
    + idna==3.20
    + requests==2.34.2
    + urllib3==2.8.0

``uv add`` は、次の 3 つの処理をまとめて行う。

#. ``pyproject.toml`` の ``dependencies`` に ``requests`` を追加する。
#. 依存関係を解決し、``uv.lock`` を更新する（requests が使う certifi などの間接的な依存パッケージも含めて、6 つのパッケージのバージョンが決まった）。
#. ``uv.lock`` のとおりに ``.venv`` を更新する（5 つのパッケージが入った。残りの 1 つはプロジェクト自身である）。

``pyproject.toml`` は次のようになる。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（抜粋）

   dependencies = [
       "requests>=2.34.2",
   ]

``uv add`` でバージョンを指定しなかった場合は、その時点の最新バージョン以上（``>=2.34.2``）という条件が書き込まれる。``pyproject.toml`` には「使ってよいバージョンの条件」を書き、実際に使うバージョンは ``uv.lock`` に記録される。この役割分担は\ :doc:`06_lock_and_sync`\ で詳しく説明する。

pip の ``pip install`` と違い、``uv add`` は ``pyproject.toml`` も更新する。そのため、何を入れたかを別途 ``requirements.txt`` に書き写す必要はない。

複数のパッケージは、``uv add requests rich`` のように並べて一度に追加できる。

バージョンの条件を指定する
--------------------------

バージョンの条件を指定して追加することもできる。PowerShell では ``<`` や ``>`` が特別な意味を持つため、条件は引用符で囲む。

.. code-block:: ps1con
   :linenos:

   PS> uv add "httpx>=0.28,<1"
   Resolved 11 packages in 40ms
   Installed 5 packages in 305ms
    + anyio==4.16.0
    + h11==0.16.0
    + httpcore==1.0.9
    + httpx==0.29.0
    + typing-extensions==4.16.0

主な書き方を\ :numref:`table-version-specifiers` に示す。これは PEP 440 で定められた書き方で、pip と同じである。

.. _table-version-specifiers:

.. list-table:: バージョンの条件の書き方
   :header-rows: 1
   :widths: 30 70

   * - 書き方
     - 意味
   * - ``requests``
     - 任意のバージョン（``uv add`` では最新バージョン以上の条件が書き込まれる）
   * - ``requests==2.34.2``
     - 2.34.2 だけ
   * - ``requests>=2.31``
     - 2.31 以上
   * - ``httpx>=0.28,<1``
     - 0.28 以上、1 未満
   * - ``requests~=2.31``
     - 2.31 以上、3 未満（互換リリース。``>=2.31,<3`` と同じ）
   * - ``requests!=2.32.0``
     - 2.32.0 以外

アプリケーションでは、``uv.lock`` でバージョンが固定されるため、``pyproject.toml`` の条件は下限だけでも困らない。他のプロジェクトから使われるライブラリでは、利用者の環境で他のパッケージと共存できるよう、条件を厳しくしすぎないことが大切である。

PyPI 以外から追加する
---------------------

Git のリポジトリや、手元のフォルダーにあるパッケージも追加できる。

.. code-block:: ps1con
   :linenos:

   PS> uv add "git+https://github.com/pallets/markupsafe" --tag 3.0.2
   PS> uv add --editable ..\slugkit

この場合、``pyproject.toml`` は次のようになる。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（抜粋）

   dependencies = [
       "markupsafe",
       "slugkit",
   ]

   [tool.uv.sources]
   markupsafe = { git = "https://github.com/pallets/markupsafe", tag = "3.0.2" }
   slugkit = { path = "../slugkit", editable = true }

``dependencies`` にはパッケージ名だけが書かれ、入手先は ``[tool.uv.sources]`` に書かれる。``[tool.uv.sources]`` は uv 独自の設定で、「このパッケージはどこから入手するか」を指定する。主な指定方法を示す。

.. list-table:: tool.uv.sources の主な指定方法
   :header-rows: 1
   :widths: 40 60

   * - 書き方
     - 意味
   * - ``{ git = "URL", tag = "v1.0" }``
     - Git のリポジトリのタグ。``branch = "main"`` や ``rev = "コミット"`` も使える
   * - ``{ path = "../pkg" }``
     - 手元のフォルダー。``editable = true`` を付けると、編集可能な形でインストールする
   * - ``{ index = "名前" }``
     - 特定のパッケージインデックス（:doc:`14_configuration`）
   * - ``{ workspace = true }``
     - 同じワークスペースのメンバー（:doc:`13_workspaces`）

入手先を ``dependencies`` と分けて書くのは、パッケージを公開したときに、利用者の環境では PyPI から入手できるようにするためである。``[tool.uv.sources]`` は uv だけが読む設定で、ビルドしたパッケージのメタデータには含まれない。

開発用の依存パッケージ
----------------------

pytest や mypy のように、開発中だけ使い、アプリケーションの実行には不要なパッケージがある。このようなパッケージは ``--dev`` を付けて追加する。

.. code-block:: ps1con
   :linenos:

   PS> uv add --dev pytest
   Resolved 17 packages in 48ms
   Installed 6 packages in 1.87s
    + colorama==0.4.6
    + iniconfig==2.3.1
    + packaging==26.4
    + pluggy==1.7.0
    + pygments==2.21.0
    + pytest==9.2.0

開発用のパッケージは、``pyproject.toml`` の ``[dependency-groups]`` の ``dev`` グループに書き込まれる。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（抜粋）

   [dependency-groups]
   dev = [
       "pytest>=9.2.0",
   ]

依存グループは PEP 735 で定められた標準の仕組みである。``dependencies`` と違い、依存グループはビルドしたパッケージのメタデータに含まれない。そのため、パッケージの利用者に pytest などが入ることはない。

依存グループ
^^^^^^^^^^^^

``dev`` 以外にも、目的ごとに名前を付けたグループを作れる。``--group`` でグループ名を指定する。

.. code-block:: ps1con
   :linenos:

   PS> uv add --group lint ruff
   Resolved 18 packages in 32ms
   Installed 1 package in 146ms
    + ruff==0.17.6

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（抜粋）

   [dependency-groups]
   dev = [
       "pytest>=9.2.0",
   ]
   lint = [
       "ruff>=0.17.6",
   ]

``dev`` グループは特別なグループで、``uv sync`` や ``uv run`` で既定でインストールされる。それ以外のグループは、指定した場合にだけインストールされる。

.. list-table:: 依存グループを選ぶオプション（uv sync、uv run など）
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 意味
   * - なし
     - 既定のグループ（``dev``）を入れる
   * - ``--group lint``
     - 既定のグループに加えて ``lint`` を入れる
   * - ``--only-group lint``
     - ``lint`` だけを入れる（プロジェクトの依存パッケージも入れない）
   * - ``--all-groups``
     - すべてのグループを入れる
   * - ``--no-dev``
     - ``dev`` を入れない（本番環境向け）
   * - ``--no-default-groups``
     - 既定のグループを入れない

既定で入れるグループは、``pyproject.toml`` の ``[tool.uv]`` で変更できる。

.. code-block:: toml
   :linenos:

   [tool.uv]
   default-groups = ["dev", "lint"]

.. note::

   ``uv add --group lint ruff`` を実行した直後は、``.venv`` に ruff が入っている。しかし、その後に ``uv sync`` や ``uv run`` などを実行すると、既定のグループ以外のパッケージは ``.venv`` から削除される。これは、uv が ``.venv`` を ``uv.lock`` と選んだグループに正確に一致させるためである（:doc:`06_lock_and_sync`）。

オプションの依存関係（extras）
------------------------------

パッケージの利用者が、必要に応じて追加で入れられる依存パッケージを「オプションの依存関係」または「extras」と呼ぶ。``pip install "requests[socks]"`` の ``[socks]`` がこれにあたる。``--optional`` に名前を付けて追加する。

.. code-block:: ps1con
   :linenos:

   PS> uv add --optional fast orjson
   Resolved 19 packages in 354ms
   Prepared 1 package in 114ms
   Installed 1 package in 84ms
    + orjson==3.13.0

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（抜粋）

   [project.optional-dependencies]
   fast = [
       "orjson>=3.13.0",
   ]

依存グループとの違いは、利用者に見えるかどうかである。オプションの依存関係はパッケージのメタデータに含まれ、利用者が ``<パッケージ名>[fast]`` の形で選べる。依存グループは開発者のためのもので、利用者には見えない。

プロジェクトでオプションの依存関係を入れるには、``uv sync --extra fast`` または ``uv sync --all-extras`` を使う。

依存パッケージの削除
--------------------

依存パッケージは ``uv remove`` で削除する。

.. code-block:: ps1con
   :linenos:

   PS> uv remove httpx
   Resolved 14 packages in 37ms
   Uninstalled 7 packages in 114ms
    - anyio==4.16.0
    - h11==0.16.0
    - httpcore==1.0.9
    - httpx==0.29.0
    - orjson==3.13.0
    - ruff==0.17.6
    - typing-extensions==4.16.0

``pyproject.toml`` から httpx が消え、httpx だけが使っていた anyio などの間接的な依存パッケージも ``.venv`` から削除される。pip の ``pip uninstall`` では、間接的な依存パッケージは残ってしまう。

この出力では、orjson（オプションの依存関係）と ruff（``lint`` グループ）も削除されている。前の節の注意で説明したとおり、選ばれていないグループとオプションの依存関係は ``.venv`` に残らないためである。開発用のパッケージは ``uv remove --dev``、グループのパッケージは ``uv remove --group lint`` で削除する。

依存関係の確認（uv tree）
-------------------------

``uv tree`` は、依存関係を木構造で表示する。

.. code-block:: ps1con
   :linenos:

   PS> uv tree --depth 1
   Resolved 19 packages in 2ms
   hello v0.1.0
   ├── httpx v0.29.0
   ├── requests v2.34.2
   ├── orjson v3.13.0 (extra: fast)
   └── pytest v9.2.0 (group: dev)

``--depth`` で表示する深さを指定できる。主なオプションを示す。

.. list-table:: uv tree の主なオプション
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 意味
   * - ``--depth <数>``
     - 表示する深さを指定する
   * - ``--outdated``
     - より新しいバージョンがあるパッケージに、最新バージョンを併せて表示する
   * - ``--invert``
     - 逆向きの木（どのパッケージから使われているか）を表示する
   * - ``--package <名前>``
     - 指定したパッケージの部分だけを表示する
   * - ``--no-dev``
     - 開発用の依存パッケージを除いて表示する

サンプルコード
--------------

``examples/ch05_wordcount`` は、テキストファイルの単語を数えて表示するコマンドである。表の表示に rich を使い、開発用のグループに pytest、mypy、ruff を入れている。

.. literalinclude:: ../examples/ch05_wordcount/pyproject.toml
   :language: toml
   :linenos:
   :caption: examples/ch05_wordcount/pyproject.toml

``[tool.pytest]`` と ``[tool.ruff]`` は、それぞれ pytest と ruff の設定である（:doc:`10_dev_tools`）。依存関係を表示すると、次のようになる。

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch05_wordcount
   PS> uv tree
   Resolved 17 packages in 2ms
   wordcount v0.1.0
   ├── rich v15.0.0
   │   ├── markdown-it-py v4.3.0
   │   │   └── mdurl v0.1.2
   │   └── pygments v2.21.0
   ├── mypy v2.4.1 (group: dev)
   │   ├── ast-serialize v0.13.1
   │   ├── librt v0.17.0
   │   │   └── mypy-extensions v1.2.0
   │   ├── mypy-extensions v1.2.0
   │   ├── pathspec v1.1.1
   │   └── typing-extensions v4.16.0
   ├── pytest v9.2.0 (group: dev)
   │   ├── colorama v0.4.6
   │   ├── iniconfig v2.3.1
   │   ├── packaging v26.4
   │   ├── pluggy v1.7.0
   │   └── pygments v2.21.0
   └── ruff v0.17.6 (group: dev)

実行方法は\ :doc:`07_run`\ で説明する。
