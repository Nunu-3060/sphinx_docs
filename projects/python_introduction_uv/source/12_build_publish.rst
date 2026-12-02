パッケージのビルドと公開
========================

この章では、作ったライブラリを配布できる形（パッケージ）にビルドし、PyPI などのパッケージインデックスに公開する方法を説明する。

ライブラリの作成
----------------

サンプルコード ``examples/ch12_slugkit`` は、文字列を URL に使いやすい「スラッグ」に変換する小さなライブラリである。``uv init --lib`` で作成した。

.. code-block:: ps1con
   :linenos:

   PS> uv init --lib --name slugkit ch12_slugkit
   Initialized project `slugkit` at `C:\work\examples\ch12_slugkit`

.. code-block:: text
   :linenos:

   ch12_slugkit/
   ├── .python-version
   ├── README.md
   ├── pyproject.toml
   └── src/
       └── slugkit/
           ├── __init__.py
           └── py.typed

``py.typed`` は、このパッケージが型ヒントを提供していることを、mypy などの型検査ツールに伝える目印のファイルである（PEP 561）。中身は空でよい。

.. literalinclude:: ../examples/ch12_slugkit/src/slugkit/__init__.py
   :language: python
   :linenos:
   :caption: examples/ch12_slugkit/src/slugkit/__init__.py

.. literalinclude:: ../examples/ch12_slugkit/pyproject.toml
   :language: toml
   :linenos:
   :caption: examples/ch12_slugkit/pyproject.toml

ビルドバックエンド
------------------

パッケージをビルドするツールを「ビルドバックエンド」と呼び、``pyproject.toml`` の ``[build-system]`` で指定する（PEP 517）。``uv init`` では、uv に付属するビルドバックエンド ``uv_build`` が指定される。

.. list-table:: 主なビルドバックエンド
   :header-rows: 1
   :widths: 20 40 40

   * - 名前
     - 特徴
     - ``uv init`` のオプション
   * - uv_build
     - uv と同じく Rust 製で速い。設定がほとんど要らない。純粋な Python のパッケージだけに対応する
     - 既定（``--build-backend uv``）
   * - hatchling
     - 柔軟な設定ができる。広く使われている
     - ``--build-backend hatch``
   * - setuptools
     - 最も古くからあるビルドバックエンド。C 拡張にも対応する
     - ``--build-backend setuptools``
   * - maturin
     - Rust で書いた拡張モジュールを含むパッケージ向け
     - ``--build-backend maturin``
   * - scikit-build-core
     - C/C++ の拡張モジュールを含むパッケージ向け（CMake を使う）
     - ``--build-backend scikit``

``uv_build`` は、``src/<パッケージ名>/`` にあるモジュールを自動で見つけてパッケージにする。``pyproject.toml`` の ``requires = ["uv_build>=0.13.12,<0.14.0"]`` に上限があるのは、uv_build の将来のバージョンで挙動が変わっても、ビルドが壊れないようにするためである。

C や Rust の拡張モジュールを含む場合や、特殊なファイル配置が必要な場合は、他のビルドバックエンドを選ぶ。どのビルドバックエンドを選んでも、``uv build`` でビルドできる。

ビルド（uv build）
------------------

``uv build`` で、ソース配布物（sdist）と wheel を作る。

.. code-block:: ps1con
   :linenos:

   PS> cd examples\ch12_slugkit
   PS> uv build
   Building source distribution...
   Building wheel from source distribution...
   Successfully built dist\slugkit-0.1.0.tar.gz
   Successfully built dist\slugkit-0.1.0-py3-none-any.whl

.. list-table:: ビルドで作られるファイル
   :header-rows: 1
   :widths: 35 65

   * - ファイル
     - 内容
   * - ``slugkit-0.1.0.tar.gz``\ （sdist）
     - ソースコード一式。利用者の環境でビルドしてからインストールする
   * - ``slugkit-0.1.0-py3-none-any.whl``\ （wheel）
     - ビルド済みの配布物。展開するだけでインストールできる。``py3-none-any`` は、Python 3 ならどの OS でも使えるという意味である

ファイルは ``dist`` フォルダーに作られる。uv は、まず sdist を作り、その sdist から wheel を作る。sdist に必要なファイルが含まれていない場合は wheel のビルドが失敗するため、含め忘れに気付ける。

作った wheel が正しく使えるかは、プロジェクトと切り離した環境で読み込んで確認する。

.. code-block:: ps1con
   :linenos:

   PS> uv run --with dist\slugkit-0.1.0-py3-none-any.whl --no-project -- python -c "from slugkit import slugify; print(slugify('Héllo, uv World!'))"
   Installed 1 package in 32ms
   hello-uv-world

``--no-project`` を付けると、プロジェクト（編集可能な形でインストールされたソースコード）を使わない。``--with`` で wheel だけを入れた一時的な環境で実行されるため、wheel の中身だけで動くかを確認できる。

バージョンの管理（uv version）
------------------------------

パッケージのバージョンは ``pyproject.toml`` の ``version`` に書く。``uv version`` で表示・変更できる。

.. code-block:: ps1con
   :linenos:

   PS> uv version
   slugkit 0.1.0
   PS> uv version --bump patch --dry-run
   slugkit 0.1.0 => 0.1.1
   PS> uv version --bump minor --bump beta --dry-run
   slugkit 0.1.0 => 0.2.0b1

``--bump`` には ``major``、``minor``、``patch`` などを指定する。``--dry-run`` を付けると、変更後のバージョンを表示するだけで、ファイルは変更しない。付けなければ ``pyproject.toml`` と ``uv.lock`` が更新される。``uv version 1.0.0`` のように、バージョンを直接指定することもできる。

.. list-table:: uv version --bump に指定できる主な値
   :header-rows: 1
   :widths: 25 35 40

   * - 値
     - 意味
     - 例（0.1.0 から）
   * - ``major``
     - メジャーバージョンを上げる
     - 1.0.0
   * - ``minor``
     - マイナーバージョンを上げる
     - 0.2.0
   * - ``patch``
     - パッチバージョンを上げる
     - 0.1.1
   * - ``alpha`` / ``beta`` / ``rc``
     - プレリリース版にする（他の値と組み合わせて使う）
     - ``--bump minor --bump beta`` で 0.2.0b1
   * - ``stable``
     - プレリリース版を正式版にする
     - 0.2.0b1 から 0.2.0

公開（uv publish）
------------------

ビルドしたパッケージは、``uv publish`` で PyPI に公開できる。公開は取り消しが難しいため、本書の動作確認では実行していない。ここでは手順だけを説明する。

PyPI の認証
^^^^^^^^^^^

PyPI に公開するには、PyPI のアカウントで作った API トークンが必要である。ユーザー名とパスワードでの公開はできない。トークンは ``--token`` オプションか環境変数 ``UV_PUBLISH_TOKEN`` で渡す。

.. code-block:: ps1con
   :linenos:

   PS> $env:UV_PUBLISH_TOKEN = "pypi-..."
   PS> uv publish

``uv publish`` は、``dist`` フォルダーにあるファイルをアップロードする。トークンはコマンドの履歴やスクリプトに残らないよう注意する。

GitHub Actions から公開する場合は、トークンを使わない「Trusted Publishing」を使うとよい。PyPI のプロジェクトの設定で、公開を許可する GitHub のリポジトリとワークフローを登録しておくと、``uv publish`` が自動で短期間だけ有効な認証情報を取得する。

TestPyPI で試す
^^^^^^^^^^^^^^^

本番の PyPI に公開する前に、テスト用の TestPyPI で手順を確認するとよい。``pyproject.toml`` に TestPyPI をインデックスとして登録する。

.. code-block:: toml
   :linenos:
   :caption: pyproject.toml（追加する部分）

   [[tool.uv.index]]
   name = "testpypi"
   url = "https://test.pypi.org/simple/"
   publish-url = "https://test.pypi.org/legacy/"
   explicit = true

``publish-url`` はアップロード先、``url`` はパッケージを取得するときの URL である。``explicit = true`` は、このインデックスを通常のパッケージの取得には使わないという指定である（:doc:`14_configuration`）。

TestPyPI のアカウントで作ったトークンを使い、``--index`` で公開先を指定する。

.. code-block:: ps1con
   :linenos:

   PS> uv publish --index testpypi --token pypi-...

公開できたら、別の環境でインストールできるか確認する。

.. code-block:: ps1con
   :linenos:

   PS> uv run --with slugkit --index https://test.pypi.org/simple/ --no-project -- python -c "import slugkit"

.. note::

   PyPI と TestPyPI では、同じ名前のパッケージを他の人が既に公開していることがある。実際に試す場合は、パッケージ名を自分専用の名前に変えること。また、一度公開したバージョン番号のファイルは、削除しても同じ番号で再公開できない。
