Python のバージョン管理
=======================

uv は、Python 本体のダウンロードとインストールもできる。この章では、uv で Python のバージョンを管理する方法を説明する。pyenv や Python インストールマネージャーを使ったことがあれば、それに近い機能だと考えてよい。

uv が扱う 2 種類の Python
-------------------------

uv は、Python を次の 2 種類に分けて扱う。

.. list-table:: uv が扱う Python
   :header-rows: 1
   :widths: 25 45 30

   * - 種類
     - 内容
     - 例
   * - 管理対象の Python（managed Python）
     - uv がダウンロードしてインストールした Python。``uv python dir`` で表示されるフォルダーに置かれる
     - ``uv python install 3.13`` で入れた Python
   * - システムの Python（system Python）
     - uv 以外の方法で入れた Python
     - python.org のインストーラー、Python インストールマネージャー、Microsoft Store、winget などで入れた Python

uv がダウンロードする Python は、python-build-standalone プロジェクトがビルドしたものである。インストーラーを使わずに展開するだけで動くように作られており、レジストリや PATH を変更しない。そのため、システムの Python と共存させても互いに影響しない。

利用できる Python の一覧
------------------------

``uv python list`` で、インストール済みの Python と、ダウンロードできる Python の一覧を表示できる。

.. code-block:: ps1con
   :linenos:

   PS> uv python list
   cpython-3.16.0a2-windows-x86_64-none                 <download available>
   cpython-3.16.0a2+freethreaded-windows-x86_64-none    <download available>
   cpython-3.15.2-windows-x86_64-none                   <download available>
   cpython-3.15.2+freethreaded-windows-x86_64-none      <download available>
   cpython-3.14.10-windows-x86_64-none                  <download available>
   cpython-3.14.10+freethreaded-windows-x86_64-none     <download available>
   cpython-3.14.6-windows-x86_64-none                   C:\Users\user\AppData\Local\Python\pythoncore-3.14-64\python.exe
   cpython-3.14.6-windows-x86_64-none                   C:\Users\user\AppData\Local\Python\bin\python.exe
   cpython-3.13.18-windows-x86_64-none                  <download available>
   cpython-3.13.18+freethreaded-windows-x86_64-none     <download available>
   cpython-3.12.16-windows-x86_64-none                  <download available>
   cpython-3.11.18-windows-x86_64-none                  <download available>

出力の一部（同じ Python を指す別名の行）は省略した。``<download available>`` はダウンロードできる Python、パスが表示されているものはインストール済みの Python である。この例では、Python インストールマネージャーで入れた Python 3.14.6 が見つかっている。``+freethreaded`` は、GIL（グローバルインタープリターロック）を無効にしたフリースレッド版である。インストール済みのものだけを表示したい場合は、``--only-installed`` を付ける。

Python のインストール
---------------------

``uv python install`` でバージョンを指定してインストールする。

.. code-block:: ps1con
   :linenos:

   PS> uv python install 3.13
   Downloading cpython-3.13.18-windows-x86_64-none (download) (21.4MiB)
    Downloaded cpython-3.13.18-windows-x86_64-none (download)
   Installed Python 3.13.18 in 5.02s
    + cpython-3.13.18-windows-x86_64-none (python3.13.exe)
   warning: `C:\Users\user\.local\bin` is not on your PATH. To use installed Python executables, run `$env:PATH = "C:\Users\user\.local\bin;$env:PATH"` or `uv python update-shell`.

``3.13`` のようにマイナーバージョンまで指定すると、その系列の最新のパッチバージョン（ここでは 3.13.18）が入る。``3.13.5`` のようにパッチバージョンまで指定することもできる。複数のバージョンを一度に入れる場合は、``uv python install 3.12 3.13`` のように並べる。

インストールした Python は、``uv python dir`` で表示されるフォルダーに置かれる。Windows の既定の場所は ``%APPDATA%\uv\python`` である。

.. code-block:: ps1con
   :linenos:

   PS> uv python dir
   C:\Users\user\AppData\Roaming\uv\python

5 行目の警告は、``python3.13.exe`` という実行ファイルを ``%USERPROFILE%\.local\bin`` に置いたが、そのフォルダーが PATH に無いことを知らせている。uv を通して使う場合（``uv run`` など）は PATH に無くても問題ない。ターミナルから ``python3.13`` と打って直接使いたい場合は、``uv python update-shell`` を実行して PATH に追加する。

.. note::

   実際には、Python を明示的にインストールする機会は少ない。プロジェクトが必要とする Python が見つからない場合、``uv run`` や ``uv sync`` が自動でダウンロードするためである。

インストールの確認と削除
------------------------

インストール済みの Python は、``--only-installed`` を付けた ``uv python list`` で確認できる。

.. code-block:: ps1con
   :linenos:

   PS> uv python list --only-installed
   cpython-3.14.6-windows-x86_64-none     C:\Users\user\AppData\Local\Python\pythoncore-3.14-64\python.exe
   cpython-3.14.6-windows-x86_64-none     C:\Users\user\AppData\Local\Python\bin\python.exe
   cpython-3.13.18-windows-x86_64-none    C:\Users\user\AppData\Roaming\uv\python\cpython-3.13.18-windows-x86_64-none\python.exe
   cpython-3.13.18-windows-x86_64-none    C:\Users\user\AppData\Roaming\uv\python\cpython-3.13-windows-x86_64-none\python.exe

出力の一部は省略した。``cpython-3.13-windows-x86_64-none`` は、``cpython-3.13.18-...`` を指すジャンクション（フォルダーへの参照）である。後で 3.13 系の新しいパッチバージョンに更新したときに、このジャンクションの参照先が切り替わる。仮想環境はこちらのパスを参照するため、パッチバージョンを更新しても仮想環境を作り直す必要がない。

uv が管理する Python の更新と削除には、次のコマンドを使う。

.. code-block:: ps1con
   :linenos:

   PS> uv python upgrade 3.13
   PS> uv python uninstall 3.13

``uv python upgrade`` は、指定した系列を最新のパッチバージョンに更新する。uv が管理していない Python（システムの Python）は、uv では更新・削除できない。

使う Python の探し方
--------------------

``uv python find`` は、uv が実際に使う Python を表示する。次の例は、プロジェクトの外のフォルダーで実行したものである。

.. code-block:: ps1con
   :linenos:

   PS> uv python find
   C:\Users\user\AppData\Roaming\uv\python\cpython-3.13-windows-x86_64-none\python.exe

Python 3.14（システムの Python）もインストールされているが、uv が管理する 3.13 が選ばれている。理由は後述の ``python-preference`` で説明する。プロジェクトの中で実行すると、そのプロジェクトの仮想環境（``.venv``）の Python が表示される。

uv は、次の順序で Python を探す（:numref:`fig-python-discovery`）。

#. 使うバージョンを決める。``--python`` オプション（環境変数 ``UV_PYTHON`` でも指定できる）があればそれを使い、無ければ ``.python-version`` ファイルを使う。プロジェクトの中では、``pyproject.toml`` の ``requires-python`` も満たす必要がある。
#. 条件を満たす Python を探す。既定では、管理対象の Python を優先し、次にシステムの Python（PATH 上の ``python.exe``、Windows のレジストリに登録された Python）を探す。
#. 見つからなければ、条件を満たす Python を自動でダウンロードする。

.. _fig-python-discovery:

.. graphviz::
   :caption: uv が Python を選ぶ流れ（既定の設定の場合）
   :align: center

   digraph discovery {
       rankdir=TB;
       node [shape=box, style="rounded,filled", fillcolor="#f5f5f5", fontsize=11];
       edge [fontsize=10, color="#666666"];

       request [label="使うバージョンを決める\n--python（UV_PYTHON）＞ .python-version\n（プロジェクトでは requires-python も満たす）", fillcolor="#e8f0fe"];
       managed [label="1. 管理対象の Python\n（uv python install で入れたもの）"];
       system [label="2. システムの Python\n（PATH 上の python.exe、レジストリ）"];
       download [label="3. 自動でダウンロードしてインストール"];
       use [label="その Python を使う", shape=ellipse, fillcolor="#e6f4ea"];

       request -> managed;
       managed -> use [label="見つかった"];
       managed -> system [label="無い"];
       system -> use [label="見つかった"];
       system -> download [label="無い"];
       download -> use;
   }

この優先順位は、設定 ``python-preference`` で変えられる。

.. list-table:: python-preference の値
   :header-rows: 1
   :widths: 25 75

   * - 値
     - 意味
   * - ``managed``\ （既定値）
     - 管理対象の Python を優先する。無ければシステムの Python を使い、それも無ければダウンロードする
   * - ``only-managed``
     - 管理対象の Python だけを使う（``--managed-python`` と同じ）
   * - ``system``
     - システムの Python を優先する
   * - ``only-system``
     - システムの Python だけを使い、ダウンロードもしない（``--no-managed-python`` と同じ）

.. note::

   既定値は ``managed`` なので、uv で Python をインストールすると、それまで使っていたシステムの Python より優先されることがある。本書の動作確認でも、Python 3.13 を入れた後に、``.python-version`` の無いフォルダーで ``uv venv`` を実行すると、システムの Python 3.14 ではなく 3.13 が選ばれた（:doc:`11_pip_interface`）。使うバージョンを明確にしたい場合は、次に説明する ``.python-version`` で固定する。

バージョンの固定（.python-version）
-----------------------------------

``uv python pin`` は、カレントフォルダーに ``.python-version`` ファイルを作り、使う Python のバージョンを固定する。pyenv の ``pyenv local`` に相当する。

.. code-block:: ps1con
   :linenos:

   PS> uv python pin 3.13
   Pinned `.python-version` to `3.13`
   PS> Get-Content .python-version
   3.13
   PS> uv python pin 3.14
   Updated `.python-version` from `3.13` -> `3.14`

``.python-version`` は、バージョン番号だけを書いた 1 行のテキストファイルである。uv は、カレントフォルダーから親フォルダーへ向かってこのファイルを探す。``uv init`` でプロジェクトを作ると、このファイルも自動で作られる（:doc:`04_create_project`）。

``.python-version`` はリポジトリに含めるとよい。チームの全員が同じバージョンの Python を使えるようになる。

requires-python との関係
------------------------

プロジェクトの ``pyproject.toml`` には、``requires-python`` という項目がある。2 つの違いは次のとおりである。

.. list-table:: requires-python と .python-version の違い
   :header-rows: 1
   :widths: 25 35 40

   * - 項目
     - 書く場所
     - 意味
   * - ``requires-python``
     - ``pyproject.toml`` の ``[project]``
     - このプロジェクトが動作する Python の範囲（例：``>=3.12``）。パッケージを公開すると、利用者にも伝わる
   * - ``.python-version``
     - プロジェクトのフォルダー
     - 開発で実際に使う Python のバージョン（例：``3.14``）

``requires-python`` は「動く範囲」、``.python-version`` は「開発で使う 1 つのバージョン」である。``.python-version`` は ``requires-python`` の範囲に入っている必要がある。範囲外の Python を指定すると、uv は警告を出す。

.. code-block:: ps1con
   :linenos:

   PS> uv python find 3.13
   warning: The requested interpreter resolved to Python 3.13.18, which is incompatible with the project's Python requirement: `>=3.14` (from `project.requires-python`)
   C:\Users\user\AppData\Roaming\uv\python\cpython-3.13-windows-x86_64-none\python.exe

この例は、``requires-python = ">=3.14"`` のプロジェクトの中で 3.13 を探したため、警告が出ている。

一時的に別のバージョンを使う
----------------------------

多くのコマンドは ``--python``\ （短縮形 ``-p``）オプションで、使う Python をその場で指定できる。たとえば、作ったプログラムが古いバージョンでも動くか確かめたい場合は、次のようにする。

.. code-block:: ps1con
   :linenos:

   PS> uv run --python 3.13 python --version
   Using CPython 3.13.18
   Removed virtual environment at: .venv
   Creating virtual environment at: .venv
   Installed 14 packages in 1.90s
   Python 3.13.18

指定したバージョンが無ければ、自動でダウンロードされる。出力の 3～4 行目のとおり、プロジェクトの中でこのオプションを使うと、``.venv`` がそのバージョンで作り直される点に注意する。次に ``--python`` を付けずに ``uv run`` を実行すると、``.python-version`` のバージョンで再び作り直される。
