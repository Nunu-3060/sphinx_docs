ワークスペース
==============

プロジェクトが大きくなると、共通のライブラリとそれを使うアプリケーションのように、複数のパッケージを 1 つのリポジトリで管理したくなることがある。uv では、これを「ワークスペース」で実現する。この章では、ワークスペースの作り方と使い方を説明する。

ワークスペースとは
------------------

ワークスペースは、複数のパッケージ（メンバー）をまとめて管理する仕組みである。Rust の Cargo のワークスペースを参考にしている。

ワークスペースには、次の特徴がある。

* ワークスペース全体で 1 つの ``uv.lock`` を共有する。すべてのメンバーが、同じバージョンの依存パッケージを使う。
* ワークスペースのルート（最上位のフォルダー）に 1 つの ``.venv`` を作る。
* メンバー同士は、互いに依存できる。依存先のメンバーは編集可能な形でインストールされるため、変更がすぐに反映される。

サンプルコード ``examples/ch13_workspace`` の構成を\ :numref:`fig-workspace` に示す。ToDo の一覧を表示するアプリケーション（todo-app）が、ToDo の項目を扱うライブラリ（todo-core）を使う。

.. _fig-workspace:

.. graphviz::
   :caption: ワークスペースの構成
   :align: center

   digraph workspace {
       rankdir=TB;
       node [shape=box, style="rounded,filled", fontsize=11];
       edge [fontsize=10, color="#666666"];

       subgraph cluster_ws {
           label="ch13_workspace（ワークスペースのルート）";
           fontsize=11;
           style="rounded";
           root [label="todo-app\n（ルートのプロジェクト）\npyproject.toml, src/todo_app/", fillcolor="#e8f0fe"];
           core [label="todo-core\n（メンバー）\npackages/todo-core/", fillcolor="#e8f0fe"];
           lock [label="uv.lock\n（全体で 1 つ）", fillcolor="#fef7e0"];
           venv [label=".venv\n（全体で 1 つ）", fillcolor="#e6f4ea"];
       }

       root -> core [label="依存する\n{ workspace = true }"];
       root -> lock [style=dashed, arrowhead=none];
       core -> lock [style=dashed, arrowhead=none];
       lock -> venv [label="uv sync"];
   }

ワークスペースの作成
--------------------

まず、ルートとなるプロジェクトを作る。

.. code-block:: ps1con
   :linenos:

   PS> uv init --package --name todo-app ch13_workspace
   Initialized project `todo-app` at `C:\work\examples\ch13_workspace`
   PS> cd ch13_workspace

次に、ルートのフォルダーの中でメンバーとなるプロジェクトを作る。既存のプロジェクトの中で ``uv init`` を実行すると、新しいプロジェクトは自動でワークスペースのメンバーとして登録される。

.. code-block:: ps1con
   :linenos:

   PS> uv init --lib --name todo-core packages/todo-core
   Adding `todo-core` as member of workspace `C:\work\examples\ch13_workspace`
   Initialized project `todo-core` at `C:\work\examples\ch13_workspace\packages\todo-core`

ルートの ``pyproject.toml`` に、``[tool.uv.workspace]`` が追加される。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（追加された部分）

   [tool.uv.workspace]
   members = [
       "packages/todo-core",
   ]

``members`` には、メンバーのフォルダーを書く。``"packages/*"`` のようにワイルドカードも使える。メンバーから外したいフォルダーは ``exclude`` に書く。

メンバーへの依存
----------------

ルートのプロジェクトから todo-core を使うには、通常の依存パッケージと同じく ``uv add`` で追加する。

.. code-block:: ps1con
   :linenos:

   PS> uv add todo-core
   Using CPython 3.14.6 interpreter at: C:\Users\user\AppData\Local\Python\pythoncore-3.14-64\python.exe
   Creating virtual environment at: .venv
   Resolved 2 packages in 7ms
      Building todo-app @ file:///C:/work/examples/ch13_workspace
      Building todo-core @ file:///C:/work/examples/ch13_workspace/packages/todo-core
         Built todo-app @ file:///C:/work/examples/ch13_workspace
         Built todo-core @ file:///C:/work/examples/ch13_workspace/packages/todo-core
   Prepared 2 packages in 50ms
   Installed 2 packages in 37ms
    + todo-app==0.1.0 (from file:///C:/work/examples/ch13_workspace)
    + todo-core==0.1.0 (from file:///C:/work/examples/ch13_workspace/packages/todo-core)

uv は todo-core がワークスペースのメンバーであることを認識し、PyPI ではなくワークスペースから入手するよう、``[tool.uv.sources]`` に ``{ workspace = true }`` を書き込む。完成したルートの ``pyproject.toml`` は次のとおりである。

.. literalinclude:: ../examples/ch13_workspace/pyproject.toml
   :language: toml
   :linenos:
   :caption: examples/ch13_workspace/pyproject.toml

メンバーとアプリケーションのソースコードを示す。

.. literalinclude:: ../examples/ch13_workspace/packages/todo-core/src/todo_core/__init__.py
   :language: python
   :linenos:
   :caption: examples/ch13_workspace/packages/todo-core/src/todo_core/__init__.py

.. literalinclude:: ../examples/ch13_workspace/src/todo_app/__init__.py
   :language: python
   :linenos:
   :caption: examples/ch13_workspace/src/todo_app/__init__.py

ワークスペースでの操作
----------------------

ワークスペースのどのフォルダーで実行しても、uv はワークスペース全体を対象にする。

.. code-block:: ps1con
   :linenos:

   PS> uv run todo-app
   [x] uv をインストールする
   [x] uv init でプロジェクトを作る
   [ ] ワークスペースを試す
   [ ] Docker イメージを作る
   2/4 完了
   PS> uv workspace list
   todo-app
   todo-core
   PS> uv tree
   Resolved 2 packages in 3ms
   todo-core v0.1.0
   todo-app v0.1.0
   └── todo-core v0.1.0

``uv workspace list`` は、ワークスペースのメンバーの一覧を表示する。ルートのプロジェクトもメンバーの 1 つとして扱われる。

特定のメンバーを対象にする場合は、``--package`` を使う。すべてのメンバーを対象にする場合は、``--all-packages`` を使う。

.. list-table:: ワークスペースでの主なコマンド
   :header-rows: 1
   :widths: 45 55

   * - コマンド
     - 意味
   * - ``uv sync``
     - ルートのプロジェクトとその依存パッケージを ``.venv`` に入れる
   * - ``uv sync --all-packages``
     - すべてのメンバーを ``.venv`` に入れる
   * - ``uv sync --package todo-core``
     - todo-core とその依存パッケージだけを入れる
   * - ``uv run --package todo-core pytest``
     - todo-core の環境でコマンドを実行する
   * - ``uv add --package todo-core httpx``
     - todo-core に依存パッケージを追加する
   * - ``uv build --all-packages``
     - すべてのメンバーをビルドする
   * - ``uv workspace list``
     - メンバーの一覧を表示する
   * - ``uv workspace dir --package todo-core``
     - メンバーのフォルダーのパスを表示する

すべてのメンバーをビルドすると、ルートの ``dist`` フォルダーにまとめて出力される。

.. code-block:: ps1con
   :linenos:

   PS> uv build --all-packages
   [todo-app] Building source distribution...
   [todo-core] Building source distribution...
   [todo-core] Building wheel from source distribution...
   [todo-app] Building wheel from source distribution...
   Successfully built dist\todo_app-0.1.0.tar.gz
   Successfully built dist\todo_app-0.1.0-py3-none-any.whl
   Successfully built dist\todo_core-0.1.0.tar.gz
   Successfully built dist\todo_core-0.1.0-py3-none-any.whl

ワークスペースを使うべき場面
----------------------------

ワークスペースは便利だが、すべてのメンバーが 1 つの ``uv.lock`` を共有するという制約がある。次の点を考えて使うかどうかを決める。

.. list-table:: ワークスペースとパスによる依存の比較
   :header-rows: 1
   :widths: 25 40 35

   * - 項目
     - ワークスペース
     - パスによる依存（``{ path = "..." }``）
   * - ロックファイル
     - 全体で 1 つ
     - プロジェクトごと
   * - 依存パッケージのバージョン
     - 全メンバーでそろう
     - プロジェクトごとに異なってよい
   * - ``requires-python``
     - 全メンバーの条件をすべて満たす範囲になる
     - プロジェクトごと
   * - 向いている場面
     - 一緒に開発・リリースする複数のパッケージ
     - 依存関係が衝突する、独立性の高いプロジェクト

たとえば、あるメンバーが ``numpy<2`` を必要とし、別のメンバーが ``numpy>=2`` を必要とする場合、1 つのロックファイルにまとめられないため、ワークスペースは使えない。このような場合は、それぞれを独立したプロジェクトにして、``[tool.uv.sources]`` のパス指定（:doc:`05_dependencies`）で参照する。
