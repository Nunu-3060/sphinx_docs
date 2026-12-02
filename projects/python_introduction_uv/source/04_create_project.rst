プロジェクトの作成
==================

uv の中心となる機能が、プロジェクトの管理である。この章では、``uv init`` でプロジェクトを作成し、生成されるファイルの役割を説明する。

最初のプロジェクト
------------------

``uv init`` にフォルダー名を指定すると、そのフォルダーを作ってプロジェクトを作成する。まずは最も単純な形式（``--no-package``）で作ってみる。

.. code-block:: ps1con
   :linenos:

   PS> cd C:\work
   PS> uv init --no-package hello
   Initialized project `hello` at `C:\work\hello`
   PS> cd hello
   PS> Get-ChildItem -Force -Name
   .git
   .gitignore
   .python-version
   main.py
   pyproject.toml
   README.md

既存のフォルダーをプロジェクトにしたい場合は、そのフォルダーに移動してから、フォルダー名を付けずに ``uv init`` を実行する。プロジェクト名にはフォルダー名が使われる。

生成されるファイル
------------------

生成されるファイルの役割を\ :numref:`table-init-files` に示す。

.. _table-init-files:

.. list-table:: uv init で生成されるファイル
   :header-rows: 1
   :widths: 25 75

   * - ファイル
     - 役割
   * - ``pyproject.toml``
     - プロジェクトの名前、バージョン、対応する Python、依存パッケージなどを書く設定ファイル
   * - ``.python-version``
     - 開発で使う Python のバージョン（:doc:`03_python_versions`）
   * - ``main.py``
     - プログラムの雛形
   * - ``README.md``
     - プロジェクトの説明を書くファイル（最初は空）
   * - ``.git``、``.gitignore``
     - Git のリポジトリと、Git で管理しないファイルの一覧。既に Git のリポジトリの中で実行した場合は作られない

``pyproject.toml`` の中身は次のとおりである。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml

   [project]
   name = "hello"
   version = "0.1.0"
   description = "Add your description here"
   readme = "README.md"
   requires-python = ">=3.14"
   dependencies = []

これは、PEP 621 で定められた標準の書き方である。``requires-python`` には、``uv init`` を実行したときに使った Python のバージョンが入る。``dependencies`` は依存パッケージの一覧で、次の章で説明する ``uv add`` で追加していく。

``main.py`` は、あいさつを表示するだけの雛形である。

.. code-block:: python
   :linenos:
   :caption: main.py（生成されたもの）

   def main():
       print("Hello from hello!")


   if __name__ == "__main__":
       main()

``.gitignore`` には、Python が作るファイルと仮想環境が登録されている。

.. code-block:: text
   :linenos:
   :caption: .gitignore

   # Python-generated files
   __pycache__/
   *.py[oc]
   build/
   dist/
   wheels/
   *.egg-info

   # Virtual environments
   .venv

最初の実行
----------

``uv run`` でプログラムを実行する。

.. code-block:: ps1con
   :linenos:

   PS> uv run main.py
   Using CPython 3.14.6 interpreter at: C:\Users\user\AppData\Local\Python\pythoncore-3.14-64\python.exe
   Creating virtual environment at: .venv
   Hello from hello!
   PS> Get-ChildItem -Force -Name
   .git
   .venv
   .gitignore
   .python-version
   main.py
   pyproject.toml
   README.md
   uv.lock

初めて ``uv run`` を実行すると、uv は次の処理を自動で行ってからプログラムを実行する。

#. ``.python-version`` に合う Python を探す（無ければダウンロードする）。
#. その Python で仮想環境 ``.venv`` を作る。
#. 依存関係を解決し、ロックファイル ``uv.lock`` を作る。
#. ``uv.lock`` のとおりにパッケージを ``.venv`` に入れる（この時点では依存パッケージが無いので何も入らない）。

``python -m venv`` で仮想環境を作ったり、``Activate.ps1`` で有効化したりする必要はない。これが uv のプロジェクト管理の基本的な考え方である。``uv run`` の仕組みは\ :doc:`07_run`\ で詳しく説明する。

.. note::

   ``.venv`` の中には、``*`` とだけ書いた ``.gitignore`` が自動で作られる。そのため、プロジェクトの ``.gitignore`` に書かなくても、``.venv`` が Git に登録されることはない。

.. note::

   プロジェクトをキャッシュ（既定では C ドライブ）と別のドライブに置くと、次の警告が出ることがある。動作には問題ない。原因と対処は\ :doc:`14_configuration`\ で説明する。

   .. code-block:: text
      :linenos:

      warning: Failed to hardlink files; falling back to full copy. This may lead to degraded performance.

プロジェクトの構成
------------------

:numref:`fig-project-files` に、プロジェクトの主なファイルの関係を示す。人が編集するのは ``pyproject.toml`` とソースコードで、``uv.lock`` と ``.venv`` は uv が管理する。

.. _fig-project-files:

.. graphviz::
   :caption: プロジェクトのファイルの関係
   :align: center

   digraph files {
       rankdir=LR;
       node [shape=box, style="rounded,filled", fontsize=11];
       edge [fontsize=10, color="#666666"];

       subgraph cluster_human {
           label="人が編集する";
           fontsize=11;
           style="rounded,dashed";
           pyproject [label="pyproject.toml\n（依存パッケージの条件）", fillcolor="#e8f0fe"];
           pyver [label=".python-version\n（Python のバージョン）", fillcolor="#e8f0fe"];
           code [label="ソースコード\n（main.py など）", fillcolor="#e8f0fe"];
       }

       subgraph cluster_uv {
           label="uv が管理する";
           fontsize=11;
           style="rounded,dashed";
           lock [label="uv.lock\n（解決したバージョン）", fillcolor="#fef7e0"];
           venv [label=".venv\n（仮想環境）", fillcolor="#fef7e0"];
       }

       pyproject -> lock [label="依存関係の解決"];
       lock -> venv [label="インストール"];
       pyver -> venv [label="Python の選択"];
   }

.. list-table:: リポジトリに含めるファイル
   :header-rows: 1
   :widths: 30 20 50

   * - ファイル
     - Git に含めるか
     - 理由
   * - ``pyproject.toml``
     - 含める
     - プロジェクトの定義そのものである
   * - ``.python-version``
     - 含める
     - 全員が同じ Python を使えるようにする
   * - ``uv.lock``
     - 含める
     - 全員が同じバージョンのパッケージを使えるようにする（:doc:`06_lock_and_sync`）
   * - ``.venv``
     - 含めない
     - OS やパソコンごとに異なり、``uv.lock`` からいつでも作り直せる

プロジェクトの形式
------------------

``uv init`` は、オプションによって作るプロジェクトの形式が変わる。uv 0.13.12 で確認した結果を\ :numref:`table-init-kinds` に示す。

.. _table-init-kinds:

.. list-table:: uv init の形式
   :header-rows: 1
   :widths: 22 33 45

   * - オプション
     - 生成されるソースコード
     - 特徴
   * - なし（既定）、``--app``、``--package``
     - ``src/<名前>/__init__.py``
     - パッケージとしてビルドできるアプリケーション。``[project.scripts]`` と ``[build-system]`` が付き、``uv run <名前>`` でコマンドとして実行できる
   * - ``--no-package``\ （``--app --no-package`` も同じ）
     - ``main.py``
     - パッケージにしないアプリケーション。スクリプトや Web アプリなど、配布しないプログラムに向く
   * - ``--lib``
     - ``src/<名前>/__init__.py``、``src/<名前>/py.typed``
     - 他のプログラムから使うライブラリ。型ヒントを提供することを示す ``py.typed`` が付く
   * - ``--bare``
     - なし
     - ``pyproject.toml`` だけを作る。既存のプロジェクトに uv を導入する場合に便利

.. note::

   古いバージョンの uv では、オプションを付けない ``uv init`` は ``main.py`` を作る形式（現在の ``--no-package`` に相当）だった。インターネット上の古い記事とは結果が異なる場合があるので注意する。

既定の形式（パッケージ形式のアプリケーション）で作った場合の ``pyproject.toml`` は次のとおりである。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（uv init で作成した場合）

   [project]
   name = "hello"
   version = "0.1.0"
   description = "Add your description here"
   readme = "README.md"
   requires-python = ">=3.14"
   dependencies = []

   [project.scripts]
   hello = "hello:main"

   [build-system]
   requires = ["uv_build>=0.13.12,<0.14.0"]
   build-backend = "uv_build"

``[project.scripts]`` は、``hello`` というコマンドを実行したときに、``hello`` パッケージの ``main`` 関数を呼ぶという意味である。``[build-system]`` は、パッケージのビルドに使うツール（ビルドバックエンド）を指定する。ここでは uv に付属する ``uv_build`` が指定されている（:doc:`12_build_publish`）。

この形式では、ソースコードが ``src`` フォルダーの下に置かれる（src レイアウト）。

.. code-block:: text
   :linenos:

   hello/
   ├── .python-version
   ├── README.md
   ├── pyproject.toml
   └── src/
       └── hello/
           └── __init__.py

src レイアウトでは、プロジェクトのフォルダーから ``import hello`` しても、そのままではソースコードが読み込まれない。uv がプロジェクト自体を ``.venv`` に「編集可能（editable）」な形でインストールすることで、インポートできるようになる。インストールされたパッケージを通してテストを行うことになるため、パッケージに含め忘れたファイルなどの問題に早く気付ける利点がある。

プロジェクトをコマンドとして実行するには、``uv run`` にコマンド名を指定する。

.. code-block:: ps1con
   :linenos:

   PS> uv run hello
   Creating virtual environment at: .venv
      Building hello @ file:///C:/work/hello
         Built hello @ file:///C:/work/hello
   Installed 1 package in 42ms
   Hello from hello!
   PS> uv run hello
   Hello from hello!

1 回目の実行では、プロジェクト自体をビルドして ``.venv`` にインストールしている（3～5 行目）。2 回目以降は、ソースコードを変更してもインストールし直す必要はない。編集可能な形でインストールされているため、ソースコードの変更はそのまま反映される。

どの形式を選ぶか
^^^^^^^^^^^^^^^^

迷った場合は、次のように選ぶとよい。

* 自分だけが使う小さなプログラムや、配布しない Web アプリ：``--no-package``
* コマンドとして使うツールや、テストをしっかり書くアプリケーション：既定（オプションなし）
* 他のプロジェクトから使うライブラリ：``--lib``
* 既存のプロジェクトに ``pyproject.toml`` だけ追加したい：``--bare``

形式は後から変更することもできる。``pyproject.toml`` に ``[build-system]`` を追加するか削除するかで、パッケージとして扱うかどうかが変わる。

authors の自動入力に注意する
----------------------------

``uv init`` は、Git の設定（``user.name`` と ``user.email``）から作者の情報を読み取り、``pyproject.toml`` の ``authors`` に自動で書き込む。

.. code-block:: toml
   :linenos:

   [project]
   name = "hello"
   version = "0.1.0"
   description = "Add your description here"
   readme = "README.md"
   authors = [
       { name = "Taro Yamada", email = "taro@example.com" }
   ]

この ``pyproject.toml`` を公開リポジトリに置いたり、パッケージを PyPI に公開したりすると、メールアドレスも公開される。公開したくない場合は、``--author-from none`` を付けて作成するか、作成後に ``authors`` を削除・修正する。本書のサンプルコードは、``--author-from none`` を付けて作成した。

その他のオプション
------------------

``uv init`` のその他の主なオプションを示す。

.. list-table:: uv init の主なオプション
   :header-rows: 1
   :widths: 35 65

   * - オプション
     - 意味
   * - ``--name <名前>``
     - プロジェクト名を指定する（既定ではフォルダー名）
   * - ``--python <バージョン>``
     - 使う Python のバージョンを指定する。``requires-python`` と ``.python-version`` に反映される
   * - ``--vcs none``
     - Git のリポジトリを作らない
   * - ``--no-readme``
     - ``README.md`` を作らない
   * - ``--no-pin-python``
     - ``.python-version`` を作らない
   * - ``--author-from none``
     - ``authors`` を書き込まない
   * - ``--build-backend <名前>``
     - ビルドバックエンドを選ぶ（``uv``、``hatch``、``setuptools`` など）
   * - ``--no-workspace``
     - 親フォルダーのプロジェクトのワークスペースに加えない（:doc:`13_workspaces`）

.. note::

   既存のプロジェクトのフォルダーの中（サブフォルダー）で ``uv init`` を実行すると、新しいプロジェクトは親のプロジェクトのワークスペースのメンバーとして登録される。独立したプロジェクトにしたい場合は ``--no-workspace`` を付ける。

サンプルコード
--------------

本章のサンプルコード ``examples/ch04_hello_app`` は、``uv init --no-package`` で作成し、``main.py`` に型ヒントと説明を加えたものである。

.. literalinclude:: ../examples/ch04_hello_app/main.py
   :language: python
   :linenos:
   :caption: examples/ch04_hello_app/main.py

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch04_hello_app
   PS> uv run main.py
   Hello from ch04-hello-app!
   Python 3.14.6 (C:\work\examples\ch04_hello_app\.venv\Scripts\python.exe)

実行している Python が、プロジェクトの ``.venv`` の中のものであることが分かる。
