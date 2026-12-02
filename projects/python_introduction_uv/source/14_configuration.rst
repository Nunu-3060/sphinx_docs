設定と運用
==========

この章では、uv の設定ファイルと環境変数、パッケージインデックスの指定、認証、キャッシュの管理、プロキシ環境での注意点など、uv を日常的に運用するうえで必要な知識を説明する。

設定ファイル
------------

uv の設定は、次の場所に書ける。

.. list-table:: 設定ファイルの場所
   :header-rows: 1
   :widths: 25 40 35

   * - 種類
     - 場所（Windows）
     - 適用範囲
   * - プロジェクト
     - プロジェクトの ``pyproject.toml`` の ``[tool.uv]``、または ``uv.toml``
     - そのプロジェクト
   * - ユーザー
     - ``%APPDATA%\uv\uv.toml``
     - そのユーザーのすべての作業
   * - システム
     - ``%PROGRAMDATA%\uv\uv.toml``
     - そのパソコンのすべてのユーザー

macOS と Linux では、ユーザーの設定は ``~/.config/uv/uv.toml``、システムの設定は ``/etc/uv/uv.toml`` に置く。

``pyproject.toml`` では ``[tool.uv]`` テーブルの中に書き、``uv.toml`` では先頭の ``[tool.uv]`` を付けずに書く。同じ設定を 2 つの書き方で示す。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml に書く場合

   [tool.uv]
   link-mode = "copy"
   python-preference = "only-managed"

.. code-block:: toml
   :linenos:
   :caption: uv.toml に書く場合

   link-mode = "copy"
   python-preference = "only-managed"

同じフォルダーに ``pyproject.toml`` と ``uv.toml`` の両方がある場合は、``uv.toml`` が優先される（``pyproject.toml`` の ``[tool.uv]`` は無視される）。

設定の優先順位
^^^^^^^^^^^^^^

同じ項目が複数の場所で設定されている場合は、次の順に優先される。

#. コマンドラインのオプション（例：``--link-mode copy``）
#. 環境変数（例：``UV_LINK_MODE=copy``）
#. プロジェクトの設定
#. ユーザーの設定
#. システムの設定

チームで共有したい設定（インデックスなど）はプロジェクトの設定に、自分のパソコンだけの設定（キャッシュの場所など）はユーザーの設定や環境変数に書くとよい。

主な環境変数
------------

.. list-table:: uv の主な環境変数
   :header-rows: 1
   :widths: 35 65

   * - 環境変数
     - 意味
   * - ``UV_CACHE_DIR``
     - キャッシュの場所
   * - ``UV_LINK_MODE``
     - キャッシュから環境へのインストール方法（``hardlink``、``copy`` など）
   * - ``UV_PYTHON``
     - 使う Python のバージョン（``--python`` と同じ）
   * - ``UV_PROJECT_ENVIRONMENT``
     - プロジェクトの仮想環境の場所（既定は ``.venv``）
   * - ``UV_DEFAULT_INDEX``
     - 既定のパッケージインデックス（既定は PyPI）
   * - ``UV_INDEX``
     - 追加のパッケージインデックス
   * - ``UV_OFFLINE``
     - ネットワークに接続しない（``--offline`` と同じ）
   * - ``UV_NO_CACHE``
     - キャッシュを使わない
   * - ``UV_SYSTEM_CERTS``
     - OS の証明書ストアの証明書を使う（``--system-certs`` と同じ）
   * - ``UV_LOCKED`` / ``UV_FROZEN``
     - ``--locked`` / ``--frozen`` と同じ
   * - ``UV_NO_DEV``
     - 開発用の依存グループを入れない（``--no-dev`` と同じ）
   * - ``HTTP_PROXY`` / ``HTTPS_PROXY`` / ``NO_PROXY``
     - プロキシサーバーの指定

PowerShell で、そのターミナルの中だけ環境変数を設定するには ``$env:UV_LINK_MODE = "copy"`` のようにする。常に設定したい場合は、「システムの詳細設定」→「環境変数」で、ユーザーの環境変数に登録する。

パッケージインデックス
----------------------

uv は、既定では PyPI（``https://pypi.org/simple``）からパッケージを取得する。社内のパッケージインデックスや、PyTorch のように独自のインデックスで配布されているパッケージを使う場合は、``[[tool.uv.index]]`` でインデックスを追加する。

特定のパッケージだけを別のインデックスから取得する
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

次の例は、PyTorch を CPU 版のインデックスから取得する設定である。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（抜粋）

   [project]
   dependencies = ["torch"]

   [[tool.uv.index]]
   name = "pytorch-cpu"
   url = "https://download.pytorch.org/whl/cpu"
   explicit = true

   [tool.uv.sources]
   torch = { index = "pytorch-cpu" }

``explicit = true`` を付けたインデックスは、``[tool.uv.sources]`` で明示したパッケージ（ここでは torch）の取得にだけ使われる。それ以外のパッケージは、これまでどおり PyPI から取得する。

既定のインデックスを置き換える
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

社内のミラーサーバーなど、PyPI の代わりに使うインデックスがある場合は、``default = true`` を付ける。

.. code-block:: toml
   :linenos:

   [[tool.uv.index]]
   name = "internal"
   url = "https://pypi.example.com/simple"
   default = true

複数のインデックスの扱い
^^^^^^^^^^^^^^^^^^^^^^^^

複数のインデックスがある場合、uv は既定では、パッケージが最初に見つかったインデックスだけから候補を選ぶ（``first-index`` 戦略）。pip のように全インデックスから最新のものを選ぶと、悪意のある人が社内パッケージと同じ名前のパッケージを PyPI に公開した場合に、そちらが選ばれてしまう危険がある（依存関係の混同攻撃）。uv の既定の動作は、この攻撃を防ぐ。

この動作は ``index-strategy`` の設定（環境変数 ``UV_INDEX_STRATEGY``）で変えられるが、理由が無い限り既定のままにしておく。

認証
----

認証が必要なインデックスを使う場合は、``uv auth login`` で認証情報を登録できる。

.. code-block:: ps1con
   :linenos:

   PS> uv auth login pypi.example.com
   PS> uv auth logout pypi.example.com

``uv auth login`` を実行すると、ユーザー名とパスワード（またはトークン）を尋ねられる。登録した認証情報は、そのサービスにアクセスするときに自動で使われる。登録先は ``uv auth dir`` で確認できる。

CI などでは、環境変数で認証情報を渡す。インデックス名が ``internal`` の場合は、次のようにする（インデックス名を大文字にし、``-`` を ``_`` にした名前を使う）。

.. code-block:: ps1con
   :linenos:

   PS> $env:UV_INDEX_INTERNAL_USERNAME = "user"
   PS> $env:UV_INDEX_INTERNAL_PASSWORD = "token"

認証情報を ``pyproject.toml`` の URL に直接書いてはいけない。``pyproject.toml`` はリポジトリに含めるため、認証情報が漏れてしまう。

キャッシュ
----------

uv は、ダウンロードしたパッケージやビルドしたパッケージをキャッシュに保存し、すべてのプロジェクトで共有する。Windows の既定の場所は ``%LOCALAPPDATA%\uv\cache`` である。

.. code-block:: ps1con
   :linenos:

   PS> uv cache dir
   C:\Users\user\AppData\Local\uv\cache
   PS> uv cache size --human
   warning: `uv cache size` is experimental and may change without warning. Pass `--preview-features cache-size` to disable this warning.
   289.4MiB

.. list-table:: キャッシュの管理
   :header-rows: 1
   :widths: 35 65

   * - コマンド
     - 意味
   * - ``uv cache dir``
     - キャッシュの場所を表示する
   * - ``uv cache size``
     - キャッシュの大きさを表示する（実験的）
   * - ``uv cache clean``
     - キャッシュをすべて削除する
   * - ``uv cache clean <パッケージ>``
     - 指定したパッケージのキャッシュだけを削除する
   * - ``uv cache prune``
     - 使われていない古いキャッシュを削除する。定期的に実行しても安全である
   * - ``uv cache prune --ci``
     - CI 向けに、再ダウンロードした方が速いものを削除する（:doc:`15_ci_container`）

キャッシュを削除しても、プロジェクトの ``.venv`` は壊れない（インストール方法を ``symlink`` にしている場合を除く）。次に必要になったときに、パッケージが再びダウンロードされるだけである。

キャッシュとドライブ（ハードリンクの警告）
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Windows では、uv はキャッシュから ``.venv`` へハードリンクでファイルを配置する。ハードリンクは同じドライブの中でしか作れないため、キャッシュ（C ドライブ）とプロジェクト（D ドライブなど）が別のドライブにあると、次の警告が出てコピーに切り替わる。

.. code-block:: text
   :linenos:

   warning: Failed to hardlink files; falling back to full copy. This may lead to degraded performance.
            If the cache and target directories are on different filesystems, hardlinking may not be supported.
            If this is intentional, set `export UV_LINK_MODE=copy` or use `--link-mode=copy` to suppress this warning.

コピーでも動作に問題はない。インストールが少し遅くなり、ディスクの使用量が増えるだけである。対処方法は 2 つある。

* **コピーを使うと明示する**：環境変数 ``UV_LINK_MODE`` を ``copy`` にするか、ユーザーの ``uv.toml`` に ``link-mode = "copy"`` を書く。警告が出なくなる。
* **キャッシュをプロジェクトと同じドライブに置く**：環境変数 ``UV_CACHE_DIR`` を ``D:\uv-cache`` などにする。ハードリンクが使えるようになり、速さとディスクの節約という利点を得られる。

警告の文中の ``export`` は bash の書き方である。PowerShell では ``$env:UV_LINK_MODE = "copy"`` と書く。

本書の動作確認環境もプロジェクトが D ドライブにあったため、この警告が出た。本書の出力例は、``UV_LINK_MODE`` を ``copy`` にして取得している。

プロキシと証明書
----------------

会社のネットワークなどでプロキシサーバーを経由する必要がある場合は、環境変数 ``HTTPS_PROXY`` にプロキシサーバーを設定する。

.. code-block:: ps1con
   :linenos:

   PS> $env:HTTPS_PROXY = "http://proxy.example.com:8080"

プロキシサーバーが通信の内容を検査するために独自の証明書を使っている場合は、証明書の検証でエラーになることがある。この証明書が Windows の証明書ストアに登録されていれば、``--system-certs`` を付けるか、環境変数 ``UV_SYSTEM_CERTS`` を ``1`` にすると、uv が OS の証明書ストアを使うようになり、エラーが解消する。

ネットワークに接続しない
------------------------

``--offline`` を付けると、uv はネットワークに接続せず、キャッシュにあるパッケージだけで処理する。飛行機の中など、ネットワークが使えない場所で作業する場合に使う。キャッシュに無いパッケージが必要な場合はエラーになる。
