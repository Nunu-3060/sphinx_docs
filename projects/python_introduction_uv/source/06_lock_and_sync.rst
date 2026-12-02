ロックファイルと同期
====================

uv のプロジェクト管理では、``pyproject.toml``、``uv.lock``、``.venv`` の 3 つが連携して動く。この章では、ロックファイル ``uv.lock`` の役割と、``uv lock`` と ``uv sync`` の働きを説明する。この関係を理解すると、uv の挙動を予測できるようになる。

3 つのファイルの役割
--------------------

.. list-table:: pyproject.toml、uv.lock、.venv の役割
   :header-rows: 1
   :widths: 20 40 20 20

   * - ファイル
     - 内容
     - 作る人
     - Git
   * - ``pyproject.toml``
     - 依存パッケージの条件（例：``rich>=15.0.0``）
     - 人（``uv add`` などで）
     - 含める
   * - ``uv.lock``
     - 条件を満たすように選んだ、すべてのパッケージの正確なバージョンと入手先
     - ``uv lock``
     - 含める
   * - ``.venv``
     - 実際にパッケージがインストールされた仮想環境
     - ``uv sync``
     - 含めない

この 3 つの関係を\ :numref:`fig-lock-sync` に示す。

.. _fig-lock-sync:

.. graphviz::
   :caption: uv lock と uv sync の関係
   :align: center

   digraph locksync {
       rankdir=LR;
       node [shape=box, style="rounded,filled", fontsize=11];
       edge [fontsize=10, color="#666666"];

       pyproject [label="pyproject.toml\n（条件）", fillcolor="#e8f0fe"];
       lock [label="uv.lock\n（解決結果）", fillcolor="#fef7e0"];
       venv [label=".venv\n（実体）", fillcolor="#e6f4ea"];

       pyproject -> lock [label="uv lock\n（依存関係の解決）"];
       lock -> venv [label="uv sync\n（インストール・削除）"];

       add [label="uv add / uv remove", shape=plaintext, style=""];
       run [label="uv run", shape=plaintext, style=""];
       add -> pyproject [style=dashed, label="編集"];
       add -> lock [style=dashed];
       add -> venv [style=dashed];
       run -> lock [style=dashed, label="必要なら更新"];
       run -> venv [style=dashed];
   }

* ``uv lock`` は、``pyproject.toml`` の条件をもとに依存関係を解決し、``uv.lock`` を作る（更新する）。
* ``uv sync`` は、``uv.lock`` のとおりに ``.venv`` を作る（更新する）。必要なら、その前に ``uv lock`` も行う。
* ``uv add``、``uv remove``、``uv run`` は、必要に応じて ``uv lock`` と ``uv sync`` を自動で行う。

普段は ``uv add`` と ``uv run`` を使っていれば、``uv lock`` と ``uv sync`` を意識する必要はほとんどない。明示的に使うのは、リポジトリを取得した直後に環境を作る場合や、CI で使う場合などである。

uv.lock の中身
--------------

``uv.lock`` は TOML 形式のテキストファイルである。``examples/ch05_wordcount/uv.lock`` の一部を示す。

.. code-block:: toml
   :linenos:
   :caption: uv.lock（抜粋）

   version = 1
   revision = 5
   requires-python = ">=3.14"

   [[package]]
   name = "pytest"
   version = "9.2.0"
   source = { registry = "https://pypi.org/simple" }
   dependencies = [
       { name = "colorama", marker = "sys_platform == 'win32'" },
       { name = "iniconfig" },
       { name = "packaging" },
       { name = "pluggy" },
       { name = "pygments" },
   ]

   [[package]]
   name = "rich"
   version = "15.0.0"
   source = { registry = "https://pypi.org/simple" }
   dependencies = [
       { name = "markdown-it-py" },
       { name = "pygments" },
   ]
   sdist = { url = "https://files.pythonhosted.org/packages/.../rich-15.0.0.tar.gz", hash = "sha256:edd07a48...", size = 230680, upload-time = "2026-04-12T08:24:00.75Z" }
   wheels = [
       { url = "https://files.pythonhosted.org/packages/.../rich-15.0.0-py3-none-any.whl", hash = "sha256:33bd4ef7...", size = 310654, upload-time = "2026-04-12T08:24:02.83Z" },
   ]

URL とハッシュ値は途中を省略した。各パッケージについて、次の情報が記録されている。

* 正確なバージョン（``version``）と入手先（``source``）
* そのパッケージが依存するパッケージ（``dependencies``）
* ダウンロードするファイルの URL とハッシュ値（``sdist``、``wheels``）

ハッシュ値により、ダウンロードしたファイルが改ざんされていないことを確認できる。

10 行目の ``marker = "sys_platform == 'win32'"`` は、「Windows の場合だけ colorama が必要」という意味である。このように、uv は 1 つのロックファイルに、すべての OS と Python のバージョンでの解決結果を記録する。Windows で作った ``uv.lock`` を、そのまま Linux の CI や Docker で使える。

``uv.lock`` は uv が管理するファイルなので、手で編集してはいけない。また、uv 独自の形式であり、pip などの他のツールは読めない。他のツール向けには、後述の ``uv export`` で変換する。

.. note::

   Python の標準化団体では、ロックファイルの共通形式 ``pylock.toml``\ （PEP 751）も定められている。uv は ``uv export --format pylock.toml`` でこの形式を出力できる。

ロックファイルの更新（uv lock）
-------------------------------

``pyproject.toml`` を手で編集した場合は、``uv lock`` で ``uv.lock`` を更新する。次の例では、``dependencies`` に ``"rich>=15"`` を手で追加してから実行した。

.. code-block:: ps1con
   :linenos:

   PS> uv lock
   Resolved 17 packages in 35ms
   Added markdown-it-py v4.3.0
   Added mdurl v0.1.2
   Added rich v15.0.0

``uv lock`` は、既存の ``uv.lock`` をできるだけ変えないように解決する。たとえば、``pyproject.toml`` の条件を満たしている限り、既にロックされている requests のバージョンは、新しいバージョンが公開されていても変わらない。意図しない更新が起こらないため、安心して実行できる。

``uv.lock`` が最新かどうかを確認するだけなら、``--check`` を付ける。``uv.lock`` の更新が必要な場合はエラーになる。

.. code-block:: ps1con
   :linenos:

   PS> uv lock --check
   Resolved 17 packages in 48ms
   error: The lockfile at `uv.lock` needs to be updated, but `--check` was provided.
     cause: Requirements for `hello==0.1.0` differ; added: rich>=15

   hint: To update the lockfile, run `uv lock`.

環境の同期（uv sync）
---------------------

``uv sync`` は、``.venv`` を ``uv.lock`` に一致させる。リポジトリを ``git clone`` した直後には、まず ``uv sync`` を実行すれば開発を始められる。

.. code-block:: ps1con
   :linenos:

   PS> uv sync
   Resolved 17 packages in 5ms
   Installed 3 packages in 547ms
    + markdown-it-py==4.3.0
    + mdurl==0.1.2
    + rich==15.0.0

``uv sync`` は、次のことを順に行う。

#. ``.venv`` が無ければ作る。
#. ``uv.lock`` が古ければ更新する（``uv lock`` と同じ）。
#. 足りないパッケージを入れ、バージョンが異なるパッケージを入れ替える。
#. ``uv.lock`` に無いパッケージ（選ばれていないグループを含む）を削除する。

4 番目の「削除」が pip との大きな違いである。``uv sync`` は、``.venv`` を ``uv.lock`` に「正確に」一致させる。次の例では、``--all-groups`` で全グループを入れた後、オプションなしで ``uv sync`` を実行している。

.. code-block:: ps1con
   :linenos:

   PS> uv sync --all-groups
   Resolved 17 packages in 2ms
   Installed 1 package in 103ms
    + ruff==0.17.6
   PS> uv sync
   Resolved 17 packages in 2ms
   Uninstalled 1 package in 25ms
    - ruff==0.17.6

``lint`` グループの ruff が、2 回目の ``uv sync`` で削除された。``.venv`` に手で ``uv pip install`` したパッケージも、同様に削除される。``.venv`` は「``uv.lock`` からいつでも作り直せる使い捨てのもの」と考えるとよい。余分なパッケージを残したい場合は、``--inexact`` を付ける。

uv sync の主なオプションを示す。依存グループを選ぶオプション（``--group`` など）は\ :doc:`05_dependencies`\ で説明した。

.. list-table:: uv sync の主なオプション
   :header-rows: 1
   :widths: 30 70

   * - オプション
     - 意味
   * - ``--locked``
     - ``uv.lock`` が最新でない場合はエラーにする（CI 向け）
   * - ``--frozen``
     - ``uv.lock`` が最新かどうかを確認せず、そのまま使う
   * - ``--no-dev``
     - 開発用の依存パッケージを入れない（本番環境向け）
   * - ``--extra <名前>`` / ``--all-extras``
     - オプションの依存関係を入れる
   * - ``--no-install-project``
     - プロジェクト自身を入れず、依存パッケージだけを入れる（Docker 向け）
   * - ``--inexact``
     - ``uv.lock`` に無いパッケージを削除しない
   * - ``--upgrade``
     - 依存パッケージを更新してから同期する

--locked と --frozen の違い
---------------------------

``--locked`` と ``--frozen`` は名前が似ているが、意味が異なる。``pyproject.toml`` を変更したのに ``uv.lock`` を更新していない状態で、それぞれを実行した結果を示す。

.. code-block:: ps1con
   :linenos:

   PS> uv sync --locked
   Resolved 17 packages in 29ms
   error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided.
     cause: Requirements for `hello==0.1.0` differ; added: rich>=15

   hint: To update the lockfile, run `uv lock`.
   PS> uv sync --frozen
   Checked 11 packages in 4ms

.. list-table:: --locked と --frozen
   :header-rows: 1
   :widths: 20 40 40

   * - オプション
     - uv.lock が古い場合
     - 主な用途
   * - なし
     - ``uv.lock`` を更新してから同期する
     - 普段の開発
   * - ``--locked``
     - エラーで止まる
     - CI。``uv.lock`` の更新忘れを検出する
   * - ``--frozen``
     - 古い ``uv.lock`` のまま同期する（``pyproject.toml`` との整合を確認しない）
     - ``pyproject.toml`` が手元に無い場合や、解決の時間を省きたい場合

``--frozen`` の結果を見ると、追加したはずの rich が入っていない（11 個のパッケージを確認しただけで終わっている）。``--frozen`` は確認をしないため、このように ``pyproject.toml`` と食い違ったまま気付かないことがある。CI では ``--locked`` を使うのが安全である。

依存パッケージの更新
--------------------

``uv lock`` は既存のバージョンを保つため、新しいバージョンに更新するには明示的に指示する。

.. list-table:: 依存パッケージを更新するコマンド
   :header-rows: 1
   :widths: 45 55

   * - コマンド
     - 意味
   * - ``uv lock --upgrade``
     - すべてのパッケージを、条件の範囲内で最新にする
   * - ``uv lock --upgrade-package rich``
     - rich だけを最新にする
   * - ``uv lock --upgrade-package "certifi==2025.1.31"``
     - certifi を指定したバージョンにする（条件の範囲内に限る）
   * - ``uv sync --upgrade``
     - すべて最新にしてから同期する

次の例は、間接的な依存パッケージである certifi が古いバージョンでロックされている状態から、更新を確認して最新にしたものである。

.. code-block:: ps1con
   :linenos:

   PS> uv tree --outdated --package requests
   Resolved 17 packages in 5ms
   requests v2.34.2
   ├── certifi v2025.1.31 (latest: v2026.11.20)
   ├── charset-normalizer v3.5.3
   ├── idna v3.20
   └── urllib3 v2.8.0
   PS> uv lock --upgrade-package certifi
   Resolved 17 packages in 184ms
   Updated certifi v2025.1.31 -> v2026.11.20

``uv tree --outdated`` は、新しいバージョンがあるパッケージに ``(latest: ...)`` を表示する。``uv lock --upgrade-package`` は ``uv.lock`` だけを更新するので、``.venv`` に反映するには続けて ``uv sync`` を実行する（``uv run`` を実行した場合も自動で反映される）。

``pyproject.toml`` の条件の範囲外に上げたい場合（たとえば ``rich>=15`` を 16 系にする場合）は、``pyproject.toml`` の条件自体を変える必要がある。``uv add "rich>=16"`` のように、``uv add`` で条件を指定し直すとよい。

requirements.txt への出力（uv export）
--------------------------------------

uv を使わない環境（pip しかないサーバーなど）に依存パッケージを伝えたい場合は、``uv export`` で ``requirements.txt`` 形式に変換する。

.. code-block:: ps1con
   :linenos:

   PS> uv export --no-dev --no-hashes
   Resolved 17 packages in 3ms
   # This file was autogenerated by uv via the following command:
   #    uv export --no-dev --no-hashes
   certifi==2026.11.20
       # via requests
   charset-normalizer==3.5.3
       # via requests
   idna==3.20
       # via requests
   markdown-it-py==4.3.0
       # via rich
   mdurl==0.1.2
       # via markdown-it-py
   pygments==2.21.0
       # via rich
   requests==2.34.2
       # via hello
   rich==15.0.0
       # via hello
   urllib3==2.8.0
       # via requests

ファイルに保存するには ``-o requirements.txt`` を付ける。既定ではハッシュ値も出力される。ハッシュ値付きの ``requirements.txt`` は、``pip install --require-hashes -r requirements.txt`` で改ざんの確認をしながらインストールできる。この例では、見やすくするために ``--no-hashes`` で省略した。

チームでの運用
--------------

* ``uv.lock`` は必ずリポジトリに含める。含めないと、ロックファイルの利点（再現性）が失われる。
* ライブラリでも ``uv.lock`` を含めるとよい。利用者には影響しない（パッケージのメタデータには含まれない）一方で、開発者と CI の環境をそろえられる。
* ``uv.lock`` が Git のマージで競合した場合は、手で直さない。``pyproject.toml`` の競合を解消した後、``uv lock`` を実行して作り直す。
* CI では ``uv sync --locked`` や ``uv run --locked`` を使い、``uv.lock`` の更新忘れを検出する（:doc:`15_ci_container`）。
