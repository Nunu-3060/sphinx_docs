付録 B 物理定数と単位
=====================

主要な物理定数
--------------

値は CODATA 2022 の推奨値による。「定義値」は、2019 年の SI の改定で値が厳密に定められた定数である（第 3 章）。括弧内の数字は、最後の桁の標準不確かさを表す。

.. list-table::
   :header-rows: 1
   :widths: 30 15 40 15

   * - 定数
     - 記号
     - 値
     - 備考
   * - 真空中の光速
     - :math:`c`
     - :math:`299\,792\,458\ \mathrm{m/s}`
     - 定義値
   * - プランク定数
     - :math:`h`
     - :math:`6.626\,070\,15 \times 10^{-34}\ \mathrm{J\,s}`
     - 定義値
   * - 換算プランク定数
     - :math:`\hbar = h/2\pi`
     - :math:`1.054\,571\,817 \ldots \times 10^{-34}\ \mathrm{J\,s}`
     - 定義値から計算
   * - 電気素量
     - :math:`e`
     - :math:`1.602\,176\,634 \times 10^{-19}\ \mathrm{C}`
     - 定義値
   * - ボルツマン定数
     - :math:`k_{\mathrm{B}}`
     - :math:`1.380\,649 \times 10^{-23}\ \mathrm{J/K}`
     - 定義値
   * - アボガドロ定数
     - :math:`N_{\mathrm{A}}`
     - :math:`6.022\,140\,76 \times 10^{23}\ \mathrm{mol^{-1}}`
     - 定義値
   * - 気体定数
     - :math:`R = N_{\mathrm{A}} k_{\mathrm{B}}`
     - :math:`8.314\,462\,618 \ldots\ \mathrm{J/(mol\,K)}`
     - 定義値から計算
   * - 万有引力定数
     - :math:`G`
     - :math:`6.674\,30(15) \times 10^{-11}\ \mathrm{m^3/(kg\,s^2)}`
     -
   * - 真空の誘電率
     - :math:`\varepsilon_0`
     - :math:`8.854\,187\,8188(14) \times 10^{-12}\ \mathrm{F/m}`
     -
   * - 真空の透磁率
     - :math:`\mu_0`
     - :math:`1.256\,637\,061\,27(20) \times 10^{-6}\ \mathrm{N/A^2}`
     - 2019 年の改定前は定義値
   * - 電子の質量
     - :math:`m_{\mathrm{e}}`
     - :math:`9.109\,383\,7139(28) \times 10^{-31}\ \mathrm{kg}`
     -
   * - 陽子の質量
     - :math:`m_{\mathrm{p}}`
     - :math:`1.672\,621\,925\,95(52) \times 10^{-27}\ \mathrm{kg}`
     - 電子の約 1836 倍
   * - 中性子の質量
     - :math:`m_{\mathrm{n}}`
     - :math:`1.674\,927\,500\,56(85) \times 10^{-27}\ \mathrm{kg}`
     -
   * - 原子質量定数
     - :math:`m_{\mathrm{u}}`
     - :math:`1.660\,539\,068\,92(52) \times 10^{-27}\ \mathrm{kg}`
     - 炭素 12 原子の質量の 1/12
   * - 微細構造定数
     - :math:`\alpha`
     - :math:`7.297\,352\,5643(11) \times 10^{-3} \approx 1/137.036`
     - 電磁気力の強さを表す無次元数
   * - ボーア半径
     - :math:`a_0`
     - :math:`5.291\,772\,105\,44(82) \times 10^{-11}\ \mathrm{m}`
     - 水素原子の大きさの目安
   * - リュードベリエネルギー
     - :math:`hcR_\infty`
     - :math:`13.605\,693\,122\,99(15)\ \mathrm{eV}`
     - 水素原子の電離エネルギーの目安
   * - シュテファン–ボルツマン定数
     - :math:`\sigma`
     - :math:`5.670\,374\,419 \ldots \times 10^{-8}\ \mathrm{W/(m^2\,K^4)}`
     - 定義値から計算

SciPy では、``scipy.constants`` から主な物理定数を参照できる。

.. code-block:: python
   :linenos:

   from scipy import constants

   print(constants.c)        # 真空中の光速 [m/s]
   print(constants.h)        # プランク定数 [J s]
   print(constants.k)        # ボルツマン定数 [J/K]
   print(constants.physical_constants['electron mass'])  # (値, 単位, 不確かさ)

天文学で使う量
--------------

.. list-table::
   :header-rows: 1
   :widths: 35 65

   * - 量
     - 値（おおよそ）
   * - 地球の質量
     - :math:`5.97 \times 10^{24}\ \mathrm{kg}`
   * - 地球の平均半径
     - :math:`6.37 \times 10^{6}\ \mathrm{m}`
   * - 標準重力加速度
     - :math:`9.806\,65\ \mathrm{m/s^2}`\ （定義値）
   * - 太陽の質量
     - :math:`1.99 \times 10^{30}\ \mathrm{kg}`
   * - 太陽の半径
     - :math:`6.96 \times 10^{8}\ \mathrm{m}`
   * - 太陽の光度（放射エネルギー）
     - :math:`3.83 \times 10^{26}\ \mathrm{W}`
   * - 天文単位（au）
     - :math:`1.495\,978\,707 \times 10^{11}\ \mathrm{m}`\ （定義値）
   * - 光年
     - :math:`9.46 \times 10^{15}\ \mathrm{m}`
   * - パーセク（pc）
     - :math:`3.09 \times 10^{16}\ \mathrm{m}`\ （約 3.26 光年）
   * - 宇宙の年齢
     - 約 138 億年
   * - 宇宙マイクロ波背景放射の温度
     - 約 2.725 K

SI 基本単位
-----------

.. list-table::
   :header-rows: 1
   :widths: 25 25 50

   * - 量
     - 単位（記号）
     - 定義に使う定数
   * - 時間
     - 秒（s）
     - セシウム 133 の超微細構造遷移の周波数
   * - 長さ
     - メートル（m）
     - 光速 :math:`c`
   * - 質量
     - キログラム（kg）
     - プランク定数 :math:`h`
   * - 電流
     - アンペア（A）
     - 電気素量 :math:`e`
   * - 熱力学温度
     - ケルビン（K）
     - ボルツマン定数 :math:`k_{\mathrm{B}}`
   * - 物質量
     - モル（mol）
     - アボガドロ定数 :math:`N_{\mathrm{A}}`
   * - 光度
     - カンデラ（cd）
     - 発光効率 :math:`K_{\mathrm{cd}}`

SI 接頭語
---------

.. list-table::
   :header-rows: 1
   :widths: 15 15 20 15 15 20

   * - 接頭語
     - 記号
     - 倍数
     - 接頭語
     - 記号
     - 倍数
   * - キロ
     - k
     - :math:`10^{3}`
     - ミリ
     - m
     - :math:`10^{-3}`
   * - メガ
     - M
     - :math:`10^{6}`
     - マイクロ
     - µ
     - :math:`10^{-6}`
   * - ギガ
     - G
     - :math:`10^{9}`
     - ナノ
     - n
     - :math:`10^{-9}`
   * - テラ
     - T
     - :math:`10^{12}`
     - ピコ
     - p
     - :math:`10^{-12}`
   * - ペタ
     - P
     - :math:`10^{15}`
     - フェムト
     - f
     - :math:`10^{-15}`
   * - エクサ
     - E
     - :math:`10^{18}`
     - アト
     - a
     - :math:`10^{-18}`
   * - ゼタ
     - Z
     - :math:`10^{21}`
     - ゼプト
     - z
     - :math:`10^{-21}`
   * - ヨタ
     - Y
     - :math:`10^{24}`
     - ヨクト
     - y
     - :math:`10^{-24}`
   * - ロナ
     - R
     - :math:`10^{27}`
     - ロント
     - r
     - :math:`10^{-27}`
   * - クエタ
     - Q
     - :math:`10^{30}`
     - クエクト
     - q
     - :math:`10^{-30}`

ロナ、クエタ、ロント、クエクトは、2022 年に追加された接頭語である。

よく使う単位の換算
------------------

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - 単位
     - SI での値
   * - 電子ボルト（eV）
     - :math:`1\ \mathrm{eV} = 1.602\,176\,634 \times 10^{-19}\ \mathrm{J}`\ （定義値）
   * - カロリー（cal、熱化学カロリー）
     - :math:`1\ \mathrm{cal} = 4.184\ \mathrm{J}`
   * - キロワット時（kWh）
     - :math:`1\ \mathrm{kWh} = 3.6 \times 10^{6}\ \mathrm{J}`
   * - 気圧（atm、標準大気圧）
     - :math:`1\ \mathrm{atm} = 101\,325\ \mathrm{Pa}`
   * - オングストローム（Å）
     - :math:`1\ \text{Å} = 10^{-10}\ \mathrm{m}`
   * - セルシウス温度（°C）
     - :math:`T\,[\mathrm{K}] = t\,[^\circ\mathrm{C}] + 273.15`
   * - ガウス（G、磁束密度）
     - :math:`1\ \mathrm{G} = 10^{-4}\ \mathrm{T}`
   * - 室温の熱エネルギー
     - :math:`k_{\mathrm{B}} \times 300\ \mathrm{K} \approx 0.0259\ \mathrm{eV}`
   * - 電子の静止エネルギー
     - :math:`m_{\mathrm{e}}c^2 \approx 0.511\ \mathrm{MeV}`
   * - 陽子の静止エネルギー
     - :math:`m_{\mathrm{p}}c^2 \approx 938.3\ \mathrm{MeV}`
