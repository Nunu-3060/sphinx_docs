uv とは
=======

この章では、uv がどのようなツールで、なぜ使うのかを説明する。具体的な操作は次の章から扱う。

uv の概要
---------

uv は、Astral 社が開発しているオープンソースの Python 用パッケージ・プロジェクト管理ツールである。Astral 社は、Python のリンター・フォーマッターである ruff の開発元でもある。uv は Rust で書かれており、1 つの実行ファイルとして配布されている。

uv の主な機能は次のとおりである。

.. list-table:: uv の主な機能
   :header-rows: 1
   :widths: 30 40 30

   * - 機能
     - 内容
     - 主なコマンド
   * - Python のバージョン管理
     - Python 本体をダウンロードしてインストールし、プロジェクトごとにバージョンを切り替える
     - ``uv python``
   * - プロジェクト管理
     - ``pyproject.toml`` に依存パッケージを記録し、ロックファイルと仮想環境を自動で管理する
     - ``uv init``、``uv add``、``uv sync``、``uv run``
   * - スクリプトの実行
     - 単体のスクリプトに依存パッケージを書き込み、必要な環境を自動で用意して実行する
     - ``uv run``、``uv add --script``
   * - ツールの実行
     - ruff などのコマンドラインツールを、専用の環境に入れて実行する
     - ``uvx``、``uv tool``
   * - pip 互換インターフェース
     - pip や pip-tools と同じ感覚で使える低水準のコマンド
     - ``uv pip``、``uv venv``
   * - ビルドと公開
     - パッケージをビルドし、PyPI などに公開する
     - ``uv build``、``uv publish``

従来のツールの課題
------------------

Python には標準のパッケージ管理ツールとして pip と venv があるが、実際の開発では、目的ごとに別のツールを組み合わせることが多かった。

* 依存パッケージのバージョンを固定するために pip-tools や Poetry を使う。
* 複数のバージョンの Python を使い分けるために pyenv を使う。
* ruff や black などのコマンドラインツールを入れるために pipx を使う。

この方法には、次の課題があった。

* **ツールが多い**：ツールごとに使い方と設定ファイルが異なり、覚えることが多い。チームの全員が同じツールをそろえる必要もある。
* **遅い**：依存関係の解決とインストールに時間がかかる。CI では、ジョブを実行するたびにこの時間がかかる。
* **再現しにくい**：``requirements.txt`` に直接の依存パッケージだけを書いた場合、間接的な依存パッケージのバージョンは、インストールした時期によって変わる。その結果、「自分のパソコンでは動くが、他の人のパソコンでは動かない」ということが起こる。

uv は、これらの課題をまとめて解決することを目指して作られた。

従来のツールとの対応
--------------------

uv は、従来のツールの役割をほぼすべて引き受ける。:numref:`fig-uv-tools` に対応を示す。

.. _fig-uv-tools:

.. graphviz::
   :caption: 従来のツールと uv の対応
   :align: center

   digraph tools {
       rankdir=LR;
       node [shape=box, style="rounded,filled", fillcolor="#f5f5f5", fontsize=11];
       edge [color="#888888"];

       subgraph cluster_old {
           label="従来のツール";
           fontsize=12;
           style="rounded,dashed";
           pip [label="pip\n（パッケージのインストール）"];
           venv [label="venv / virtualenv\n（仮想環境）"];
           piptools [label="pip-tools\n（バージョンの固定）"];
           poetry [label="Poetry\n（プロジェクト管理）"];
           pyenv [label="pyenv\n（Python のバージョン管理）"];
           pipx [label="pipx\n（ツールの実行）"];
           twine [label="build / twine\n（ビルドと公開）"];
       }

       subgraph cluster_uv {
           label="uv";
           fontsize=12;
           style="rounded";
           color="#de5fe9";
           uvpip [label="uv pip / uv venv", fillcolor="#f6e3f8"];
           uvproj [label="uv init / add / lock / sync / run", fillcolor="#f6e3f8"];
           uvpython [label="uv python", fillcolor="#f6e3f8"];
           uvtool [label="uvx / uv tool", fillcolor="#f6e3f8"];
           uvbuild [label="uv build / uv publish", fillcolor="#f6e3f8"];
       }

       pip -> uvpip;
       venv -> uvpip;
       piptools -> uvpip;
       piptools -> uvproj;
       poetry -> uvproj;
       pyenv -> uvpython;
       pipx -> uvtool;
       twine -> uvbuild;
   }

コマンドの対応を\ :numref:`table-tool-commands` に示す。

.. _table-tool-commands:

.. list-table:: 従来のツールと uv のコマンドの対応
   :header-rows: 1
   :widths: 45 55

   * - 従来のツール
     - uv
   * - ``python -m venv .venv``
     - ``uv venv``
   * - ``pip install requests``
     - ``uv pip install requests``\ （プロジェクトでは ``uv add requests``）
   * - ``pip-compile requirements.in``
     - ``uv pip compile requirements.in``\ （プロジェクトでは ``uv lock``）
   * - ``pip-sync requirements.txt``
     - ``uv pip sync requirements.txt``\ （プロジェクトでは ``uv sync``）
   * - ``poetry new`` / ``poetry add`` / ``poetry install``
     - ``uv init`` / ``uv add`` / ``uv sync``
   * - ``pyenv install 3.13``
     - ``uv python install 3.13``
   * - ``pyenv local 3.13``
     - ``uv python pin 3.13``
   * - ``pipx run ruff`` / ``pipx install ruff``
     - ``uvx ruff`` / ``uv tool install ruff``
   * - ``python -m build`` / ``twine upload``
     - ``uv build`` / ``uv publish``

uv の特徴
---------

速い
^^^^

uv の最大の特徴は速さである。公式の説明では、キャッシュがない状態でも pip より 10～100 倍速いとされている。速さの理由は主に次の 3 つである。

* **Rust で実装されている**：依存関係の解決、ダウンロード、展開を、ネイティブコードで並列に処理する。uv 自体を動かすために Python を起動する必要もない。
* **グローバルキャッシュ**：一度ダウンロードしたパッケージは、ユーザーごとに 1 か所のキャッシュに保存される。別のプロジェクトで同じパッケージを使う場合は、ダウンロードをせずにキャッシュから入れる。
* **リンクによるインストール**：キャッシュから仮想環境へは、ファイルをコピーする代わりにハードリンクなどで配置する。そのため、インストールが速く、ディスクの使用量も少ない。

ハードリンクは、同じドライブの中でしか作れない。Windows でキャッシュ（既定では C ドライブ）とプロジェクトが別のドライブにある場合、uv はコピーに切り替える。この場合の警告と対処は\ :doc:`14_configuration`\ で説明する。

再現性が高い
^^^^^^^^^^^^

uv はプロジェクトの依存関係を解決すると、間接的な依存パッケージも含めたすべてのバージョンを、ロックファイル ``uv.lock`` に記録する。このロックファイルをリポジトリに含めておけば、誰がいつ環境を作っても、同じバージョンのパッケージが入る。

``uv.lock`` は、Windows、macOS、Linux のすべてに対応する 1 つのファイルである（ユニバーサルなロックファイル）。OS ごとに別のファイルを作る必要はない。

1 つのツールで完結する
^^^^^^^^^^^^^^^^^^^^^^

uv は Python 本体の管理まで含めて、1 つの実行ファイルで完結する。新しいメンバーがチームに加わった場合も、uv さえインストールすれば、``uv sync`` の 1 コマンドで Python 本体と依存パッケージがそろう。

標準に従っている
^^^^^^^^^^^^^^^^

uv は、Python の標準仕様（PEP）に従っている。たとえば、プロジェクトの情報は PEP 621 で定められた ``pyproject.toml`` の ``[project]`` テーブルに書き、開発用の依存パッケージは PEP 735 の依存グループに書く。そのため、uv 独自の設定に縛られにくく、他のツールとも併用しやすい。

注意点
------

uv には多くの利点があるが、次の点に注意する。

* **開発が速い**：新しい機能が次々に追加される一方で、コマンドの出力や細かい挙動が変わることがある。チームや CI では、uv のバージョンを固定して使うとよい（:doc:`15_ci_container`）。
* **実験的な機能がある**：一部のコマンドは「実験的（experimental）」とされており、実行すると警告が出る。本書では、そのような機能はその旨を明記して紹介する。
* **conda の代わりにはならない**：uv が扱うのは PyPI などで配布される Python のパッケージである。C ライブラリや CUDA などを含めて管理したい場合は、conda などの別のツールが必要になる。
