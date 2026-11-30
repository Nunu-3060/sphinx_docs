付録 B パラメータ集
===================

本書の計算で使ったパラメータを章ごとにまとめる。特に断らない限り、格子の間隔は :math:`\Delta x = 1` である。表の「解法と時間の刻み」は主な設定で、次の計算では別の設定を使った。

* 8 章のノイマン境界の計算（FitzHugh-Nagumo 型）：陽的オイラー法、:math:`\Delta t = 0.01`
* 13 章の成長する領域（Schnakenberg、Gierer-Meinhardt）：陽的オイラー法、:math:`\Delta t = 0.8\Delta x^2/(2\max(D_u, D_v))`
* 13 章の胴体と尾の領域（Schnakenberg）：陽的オイラー法、:math:`\Delta x = 1.25`、:math:`\Delta t = 0.8\Delta x^2/(4D_v)`
* 13 章の縞の分岐点（FitzHugh-Nagumo 型）：スペクトル法、:math:`\Delta t = 0.05`

反応拡散系のモデル
------------------

.. list-table::
   :header-rows: 1
   :widths: 22 38 25 15

   * - モデル
     - パラメータ
     - 解法と時間の刻み
     - 主な章
   * - Schnakenberg
     - :math:`a = 0.1`、:math:`b = 0.9`、:math:`D_u = 1`、:math:`D_v = 40`
     - スペクトル法、:math:`\Delta t = 0.05`
     - 7、8、9、13 章
   * - Brusselator
     - :math:`a = 4.5`、:math:`b = 7.5`、:math:`D_u = 2`、:math:`D_v = 16`、:math:`\Delta x = 0.5`
     - スペクトル法、:math:`\Delta t = 0.01`
     - 9 章
   * - Gierer-Meinhardt
     - :math:`\mu = 1`、:math:`\nu = 1.5`、:math:`D_u = 1`、:math:`D_v = 30`\ （縞: :math:`\kappa = 0.1`、成長する領域: :math:`\rho_0 = 0.05`）
     - スペクトル法、:math:`\Delta t = 0.02`
     - 7、8、9、13 章
   * - FitzHugh-Nagumo 型
     - :math:`\epsilon = 4`、:math:`a_1 = 0.5`、:math:`a_0 = 0`、:math:`D_u = 1`、:math:`D_v = 20`
     - スペクトル法、:math:`\Delta t = 0.02`
     - 8、9、13、14 章
   * - Gray-Scott
     - :math:`D_u = 0.2`、:math:`D_v = 0.1`\ （:math:`F, k` は下の表）
     - 陽的オイラー法、:math:`\Delta t = 1`\ （3 次元では 0.8）
     - 10、14 章
   * - Barkley
     - :math:`a = 0.75`、:math:`b = 0.06`、:math:`\epsilon = 0.02`、:math:`\Delta x = 0.5`
     - 陽的オイラー法、:math:`\Delta t = 0.02`
     - 11 章
   * - Bär-Eiswirth
     - :math:`a = 0.84`、:math:`b = 0.07`、:math:`\epsilon = 0.06`\ （安定な螺旋）、0.08（破断）、:math:`\Delta x = 0.5`
     - 陽的オイラー法、:math:`\Delta t = 0.02`
     - 11 章
   * - Swift-Hohenberg
     - :math:`(\varepsilon, g) = (0.1, 0)`、:math:`(0.05, 0.3)`、:math:`(0.05, -0.3)`、:math:`(0.8, 0.3)`、:math:`\Delta x = 2\pi/8`
     - スペクトル法、:math:`\Delta t = 0.5`
     - 8 章

Gray-Scott モデルのパターン
---------------------------

.. list-table::
   :header-rows: 1
   :widths: 20 15 15 50

   * - 名前
     - :math:`F`
     - :math:`k`
     - 備考
   * - 波
     - 0.010
     - 0.047
     - 動き続ける
   * - 乱れた波
     - 0.026
     - 0.051
     - 動き続ける
   * - 迷路
     - 0.030
     - 0.057
     - 3 次元では層の構造
   * - 珊瑚状
     - 0.054
     - 0.062
     - ―
   * - 虫状
     - 0.058
     - 0.065
     - ランダムな種では消えやすい
   * - 斑点
     - 0.030
     - 0.062
     - ―
   * - 分裂する斑点
     - 0.0367
     - 0.0649
     - ―
   * - 穴
     - 0.039
     - 0.058
     - ―

その他の計算
------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 計算
     - パラメータ
   * - 拡散方程式（3、5 章）
     - :math:`D = 1`、:math:`r = D\Delta t/\Delta x^2 = 0.4`\ （安定）、0.6（不安定）
   * - Fisher-KPP 方程式（6 章）
     - :math:`(D, r) = (1, 1)`、:math:`(0.5, 1)`、:math:`(1, 0.5)`、:math:`(2, 2)`、:math:`\Delta x = 0.1`
   * - 双安定な系（6 章）
     - :math:`D = 1`、:math:`r = 1`、:math:`a = 0.05`\ 〜 0.95
   * - FitzHugh-Nagumo モデル（拡散なし、11 章）
     - :math:`a = 0.7`、:math:`b = 0.8`、:math:`\epsilon = 0.08`
   * - 成長する領域（13 章）
     - 初期の長さ 40、成長率 :math:`r = 0.0015`、時刻 1400 まで
   * - 反応の速さの勾配（13 章）
     - Schnakenberg モデルで :math:`\gamma` を 1 から 0.25 まで変える
   * - Young のセル・オートマトン（13 章）
     - :math:`R_1 = 3`、:math:`R_2 = 6`、:math:`w = 0.25`、0.34、0.45
   * - 多重スケール（14 章）
     - 活性・抑制のぼかしの幅（ガウス関数の標準偏差）は :math:`(32, 64)`、:math:`(16, 32)`、:math:`(8, 16)`、:math:`(4, 8)`、:math:`(2, 4)`、増減の量 0.05〜0.01
