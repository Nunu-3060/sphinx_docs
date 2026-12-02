.. _ch07:

固有値問題
==========

この章では、正方行列 :math:`A` の固有値と固有ベクトル、すなわち :math:`A\bm{v} = \lambda\bm{v}`\ （:math:`\bm{v} \ne \bm{0}`）を満たす :math:`\lambda` と :math:`\bm{v}` を数値的に求める方法を学ぶ。線形代数の講義では、固有多項式 :math:`\det(\lambda I - A) = 0` を解いて固有値を求めたが、5 次以上の代数方程式の解は一般に根号で書けない（アーベル・ルフィニの定理）ので、固有値の計算は本質的に反復法になる。しかも、固有多項式の係数を経由すると、:ref:`4 章 <ch04>`\ で見たように多項式の根は係数のわずかな誤差で大きく動くので、精度が失われる。本章では、最も単純なべき乗法から始め、逆反復法とシフト、レイリー商反復へと進んで「1 つの固有値を速く求める」方法を説明する。次に、ハウスホルダー変換による QR 分解を導入し、それを使って「すべての固有値をまとめて求める」QR 法の考え方（ヘッセンベルグ化とシフト）を、小さな対称行列で実際に動かして確かめる。最後に、NumPy・SciPy の関数（``eigh``・``eig``・``eigsh``）の使い分けと、ばね・質点系の固有振動モードの計算を扱う。

.. _ch07-applications:

固有値問題の応用
----------------

固有値問題は、工学のさまざまな場面に現れる。代表的な 3 つを挙げる。

**振動**：質点とばねからなる系や、構造物を有限要素法で離散化した系の運動方程式は :math:`M\ddot{\bm{x}} + K\bm{x} = \bm{0}` の形になる（:math:`M` は質量行列、:math:`K` は剛性行列）。:math:`\bm{x}(t) = \bm{v}\cos\omega t` とおくと :math:`K\bm{v} = \omega^2 M\bm{v}` という\ **一般化固有値問題**\ になり、固有値から固有角振動数 :math:`\omega`、固有ベクトルから振動の形（固有モード）が分かる。共振を避ける設計では、低いほうから数個の固有振動数が重要になる。本章の最後でこの計算を行う。弦や膜の振動のように連続体の固有値問題を差分法で離散化した場合も、同じ形の行列の固有値問題になる（:ref:`13 章 <ch13>`）。

**安定性解析**：線形の常微分方程式 :math:`\dot{\bm{y}} = A\bm{y}` の解は、:math:`A` が対角化できれば :math:`e^{\lambda_i t}` の 1 次結合になる。したがって、すべての固有値の実部が負なら解は 0 に減衰し、実部が正の固有値が 1 つでもあれば発散する。非線形の系でも、平衡点のまわりで線形化したヤコビ行列の固有値で安定性を判定できる。常微分方程式の数値解法の安定性も、固有値 :math:`\lambda` と刻み幅 :math:`h` の積 :math:`h\lambda` で議論する（:ref:`12 章 <ch12>`）。

**主成分分析**：:math:`m` 個のデータ点（:math:`d` 次元）を行に並べ、平均を引いた行列を :math:`X` とすると、共分散行列 :math:`C = X^{\mathrm{T}}X/(m-1)` は対称半正定値である。その固有ベクトルはデータのばらつきが大きい方向（主軸）、固有値はその方向の分散を表す。大きい固有値に対応する少数の方向だけを残せば、データの次元を減らせる。実際の計算では、:math:`C` を作らずに :math:`X` の特異値分解（:ref:`9 章 <ch09>`）を使うほうが精度がよい。

このほか、反復法の収束の速さ（反復行列のスペクトル半径、:ref:`6 章 <ch06>`）や、行列の 2 ノルムと条件数（:math:`\|A\|_2^2` は :math:`A^{\mathrm{T}}A` の最大固有値、:ref:`5 章 <ch05>`）も固有値で決まる。本章では主に\ **実対称行列**\ を扱う。実対称行列の固有値はすべて実数で、固有ベクトルは正規直交系に選べる（:math:`A = V\Lambda V^{\mathrm{T}}`、:math:`V^{\mathrm{T}}V = I`）。また、対称行列の固有値は良条件で、:math:`A` に誤差 :math:`E`\ （対称）が加わっても、各固有値の変化は :math:`\|E\|_2` 以下である。非対称行列の固有値は複素数になることがあり、固有値が行列の誤差に非常に敏感な場合もある（:numref:`ch07-library`\ で述べる）。

.. _ch07-power:

べき乗法と収束の速さ
--------------------

固有値を 1 つ求める最も単純な方法は、ベクトルに :math:`A` を繰り返しかける\ **べき乗法**\ （power method）である。:math:`A` の固有値を絶対値の大きい順に :math:`|\lambda_1| > |\lambda_2| \ge \cdots \ge |\lambda_n|`、対応する固有ベクトルを :math:`\bm{v}_i` とし、初期ベクトルを :math:`\bm{x}_0 = \sum_i c_i\bm{v}_i`\ （:math:`c_1 \ne 0`）と展開すると、

.. math::
   :label: eq-ch07-power

   A^k\bm{x}_0 = \sum_{i=1}^{n} c_i\lambda_i^k\bm{v}_i = c_1\lambda_1^k\left(\bm{v}_1 + \sum_{i=2}^{n}\frac{c_i}{c_1}\left(\frac{\lambda_i}{\lambda_1}\right)^k\bm{v}_i\right)

となる。:math:`|\lambda_i/\lambda_1| < 1` なので括弧の中の第 2 項は 0 に近づき、:math:`A^k\bm{x}_0` の向きは :math:`\bm{v}_1` に近づく。その速さは :math:`|\lambda_2/\lambda_1|^k` で決まる 1 次収束である。:math:`\lambda_1^k` は :math:`k` とともに桁あふれやアンダーフローを起こすので、実際には毎回ベクトルを正規化する。固有値の近似には\ **レイリー商**

.. math::
   :label: eq-ch07-rayleigh

   \rho(\bm{x}) = \frac{\bm{x}^{\mathrm{T}}A\bm{x}}{\bm{x}^{\mathrm{T}}\bm{x}}

を使う。:math:`\bm{x}` が固有ベクトルなら :math:`\rho(\bm{x})` はちょうど固有値になる。

.. literalinclude:: ../examples/ch07_eigenvalues/power_method.py
   :language: python
   :pyobject: power_method
   :linenos:
   :caption: power_method.py（べき乗法）

:download:`power_method.py をダウンロード <../examples/ch07_eigenvalues/power_method.py>`

停止条件には、固有値の近似の変化量ではなく残差 :math:`\|A\bm{x} - \lambda\bm{x}\|` を使った。収束が遅いときは、変化量が小さくても誤差は大きいことがあるからである（:ref:`3 章 <ch03>`）。

:math:`A` が対称なら、固有ベクトルの誤差が :math:`\varepsilon` のときレイリー商の誤差は :math:`O(\varepsilon^2)` になる。:math:`\bm{x} = \bm{v}_1 + \varepsilon\bm{d}`\ （:math:`\bm{d} \perp \bm{v}_1`、:math:`\|\bm{v}_1\| = \|\bm{d}\| = 1`）とすると、固有ベクトルの直交性から

.. math::
   :label: eq-ch07-rq-error

   \rho(\bm{x}) - \lambda_1 = \frac{\lambda_1 + \varepsilon^2\bm{d}^{\mathrm{T}}A\bm{d}}{1 + \varepsilon^2} - \lambda_1 = \frac{\varepsilon^2(\bm{d}^{\mathrm{T}}A\bm{d} - \lambda_1)}{1 + \varepsilon^2}

となり、1 次の項が消えるためである（:ref:`問 7.5 <ex-ch07-5>`）。したがって、対称行列のべき乗法では、固有値の誤差は :math:`|\lambda_2/\lambda_1|^{2k}` で減る。:numref:`fig-ch07-power-convergence` は、:math:`|\lambda_2/\lambda_1| = 0.5, 0.8, 0.95` の対称行列でこれを確かめたものである。

.. figure:: _generated/images/fig_ch07_power_convergence.svg
   :name: fig-ch07-power-convergence
   :width: 80%

   べき乗法の固有値の誤差の推移（実線）と :math:`|\lambda_2/\lambda_1|^{2k}` の目安（破線）

最初の数回は他の固有ベクトルの成分も含めて速く減るが、その後は破線と同じ傾きで減っている。:math:`|\lambda_2/\lambda_1| = 0.95` では 120 回反復しても誤差は約 :math:`10^{-8}` にとどまる。べき乗法は、絶対値が最大の固有値が他から十分離れていなければ実用にならない。また、:math:`|\lambda_1| = |\lambda_2|`\ （例えば :math:`\lambda_2 = -\lambda_1` や複素共役の対）の場合は収束しない。初期ベクトルが偶然 :math:`c_1 = 0` を満たすと理論上は :math:`\bm{v}_1` に収束しないが、実際には丸め誤差で :math:`\bm{v}_1` の成分が生じるので、乱数の初期ベクトルを使えば問題になることはまずない。

べき乗法は、行列とベクトルの積しか使わないので、大規模な疎行列にも使える。ウェブページの重要度を評価する PageRank の計算が、巨大な疎行列へのべき乗法の有名な例である。

.. _ch07-inverse:

逆反復法とシフト
----------------

べき乗法で求まるのは絶対値が最大の固有値だけである。そこで、:math:`A` の代わりに別の行列にべき乗法を適用する。:math:`A\bm{v} = \lambda\bm{v}` ならば、任意の数 :math:`\sigma` について

.. math::

   (A - \sigma I)^{-1}\bm{v} = \frac{1}{\lambda - \sigma}\bm{v}

が成り立つ。つまり :math:`(A - \sigma I)^{-1}` は :math:`A` と同じ固有ベクトルを持ち、固有値は :math:`1/(\lambda_i - \sigma)` である。:math:`\sigma` に最も近い固有値 :math:`\lambda_J` に対して :math:`1/|\lambda_J - \sigma|` が最大になるので、:math:`(A - \sigma I)^{-1}` にべき乗法を適用すれば :math:`\lambda_J` とその固有ベクトルが求まる。これを\ **シフト付き逆反復法**\ （inverse iteration）、:math:`\sigma` を\ **シフト**\ という。収束率は、:math:`\sigma` に 2 番目に近い固有値を :math:`\lambda_K` として

.. math::
   :label: eq-ch07-inverse-rate

   \frac{|\lambda_J - \sigma|}{|\lambda_K - \sigma|}

である。:math:`\sigma` を :math:`\lambda_J` に近く選ぶほど収束は速くなり、:math:`\sigma = 0` なら絶対値が最小の固有値が求まる。逆行列は計算せず、:math:`(A - \sigma I)\bm{y} = \bm{x}_k` を解く。:math:`\sigma` が一定なら LU 分解（:ref:`5 章 <ch05>`）を最初に 1 回だけ行い（:math:`O(n^3)`）、各反復では前進・後退代入（:math:`O(n^2)`）だけを行えばよい。

.. literalinclude:: ../examples/ch07_eigenvalues/power_method.py
   :language: python
   :pyobject: inverse_iteration
   :linenos:
   :caption: power_method.py（シフト付き逆反復法）

:math:`\sigma` が固有値に非常に近いと :math:`A - \sigma I` は特異に近く、連立方程式の解 :math:`\bm{y}` は大きな誤差を含む。しかし、その誤差はほとんど求めたい固有ベクトルの方向を向いているので、正規化した後の方向はむしろ正確になる。逆反復法では、悪条件な連立方程式が害にならず、かえって役に立つ。

.. _ch07-rqi:

レイリー商とレイリー商反復
--------------------------

逆反復法の収束率 :eq:`eq-ch07-inverse-rate` から、シフトを固有値に近づけるほど速く収束する。そこで、反復のたびに、その時点で最良の固有値の近似であるレイリー商をシフトに使う方法が考えられる。

.. math::
   :label: eq-ch07-rqi

   \mu_k = \rho(\bm{x}_k), \quad (A - \mu_k I)\bm{y} = \bm{x}_k, \quad \bm{x}_{k+1} = \frac{\bm{y}}{\|\bm{y}\|}

これを\ **レイリー商反復**\ （Rayleigh quotient iteration）という。固有ベクトルの誤差を :math:`\varepsilon_k` とすると、対称行列ではレイリー商の誤差が :math:`O(\varepsilon_k^2)`\ （式 :eq:`eq-ch07-rq-error`）なので、収束率 :eq:`eq-ch07-inverse-rate` の分子が :math:`O(\varepsilon_k^2)` になり、:math:`\varepsilon_{k+1} = O(\varepsilon_k^3)` となる。つまり **3 次収束**\ する（非対称行列では 2 次収束）。その代わり、シフトが毎回変わるので LU 分解を毎回やり直す必要があり、1 回の手間は :math:`O(n^3)`\ （密行列の場合）になる。また、どの固有値に収束するかは初期ベクトルで決まり、事前には指定できない。

.. literalinclude:: ../examples/ch07_eigenvalues/power_method.py
   :language: python
   :pyobject: rayleigh_quotient_iteration
   :linenos:
   :caption: power_method.py（レイリー商反復）

固有値が 10, 9, 5, 3, 2, 1 の対称行列で 3 つの方法を比べた結果を示す。

.. literalinclude:: _generated/outputs/power_method.txt
   :language: text

.. figure:: _generated/images/fig_ch07_methods.svg
   :name: fig-ch07-methods
   :width: 80%

   べき乗法・逆反復法・レイリー商反復の固有値の誤差の推移

べき乗法は :math:`|\lambda_2/\lambda_1| = 0.9` のため 216 回かかる。シフト :math:`\sigma = 9.8` の逆反復法では収束率が :math:`0.2/0.8 = 0.25` に改善され、17 回で済む。:math:`\sigma = 4.6` とすると、べき乗法では求められない内側の固有値 5 が 14 回で求まる。レイリー商反復は、初期ベクトル :math:`(1, 1, \dots, 1)` から出発して固有値 5 に収束した。誤差は :math:`10^{-1} \to 10^{-4} \to 10^{-13}` と、桁数がほぼ 3 倍ずつ増えており、3 次収束の様子がはっきり分かる（:numref:`fig-ch07-methods` の赤線）。

.. _ch07-householder:

ハウスホルダー変換と QR 分解
----------------------------

ここまでの方法は固有値を 1 つずつ求めるものだった。すべての固有値をまとめて求める標準的な方法が次節の QR 法であり、その部品が **QR 分解** :math:`A = QR`\ （:math:`Q` は直交行列、:math:`R` は上三角行列）である。QR 分解は最小二乗法（:ref:`9 章 <ch09>`）でも中心的な役割を果たす。QR 分解の計算法として、列ベクトルを順に直交化するグラム・シュミット法がよく知られているが、数値計算では丸め誤差で直交性が失われやすい。そこで、直交行列を左から次々にかけて :math:`A` を上三角行列に変形する方法を使う。

ハウスホルダー変換
^^^^^^^^^^^^^^^^^^

零でないベクトル :math:`\bm{v}` に対して

.. math::
   :label: eq-ch07-householder

   H = I - \frac{2\bm{v}\bm{v}^{\mathrm{T}}}{\bm{v}^{\mathrm{T}}\bm{v}}

で定まる行列を\ **ハウスホルダー変換**\ （Householder transformation、ハウスホルダー行列）という。:math:`H` は対称（:math:`H^{\mathrm{T}} = H`）で直交（:math:`H^{\mathrm{T}}H = I`）である。幾何学的には、:math:`\bm{v}` に垂直な超平面を鏡とする\ **鏡映**\ を表す。実際、:math:`\bm{v}` 方向の成分は符号が反転し（:math:`H\bm{v} = -\bm{v}`）、:math:`\bm{v}` に垂直な成分はそのまま残る。

QR 分解に使うのは、与えられたベクトル :math:`\bm{x}` を第 1 座標軸 :math:`\bm{e}_1` の方向に移す鏡映である。鏡映は長さを保つので、行き先は :math:`\pm\|\bm{x}\|\bm{e}_1` のどちらかである。:math:`\bm{x}` を :math:`\bm{y}` に移す鏡の法線は :math:`\bm{x} - \bm{y}` の方向なので、

.. math::
   :label: eq-ch07-householder-v

   \bm{v} = \bm{x} + \sign(x_1)\|\bm{x}\|\bm{e}_1 \quad \Longrightarrow \quad H\bm{x} = -\sign(x_1)\|\bm{x}\|\bm{e}_1

とする（:math:`\sign(0) = 1` とする）。:numref:`fig-ch07-householder` は 2 次元でのこの様子である。

.. figure:: _generated/images/fig_ch07_householder.svg
   :name: fig-ch07-householder
   :width: 70%

   ハウスホルダー変換：:math:`\bm{v}` に垂直な直線を鏡として :math:`\bm{x}` を :math:`-\|\bm{x}\|\bm{e}_1` に移す

符号を :math:`x_1` と同じに選ぶのは、:math:`\bm{v}` の第 1 成分 :math:`x_1 + \sign(x_1)\|\bm{x}\|` で同符号の数の足し算にするためである。逆の符号を選ぶと、:math:`\bm{x}` がもともと :math:`\bm{e}_1` 方向に近い場合に :math:`x_1 - \|\bm{x}\|` が桁落ち（:ref:`2 章 <ch02>`）を起こし、:math:`\bm{v}` の向きが不正確になる（:ref:`問 7.2 <ex-ch07-2>`）。

.. literalinclude:: ../examples/ch07_eigenvalues/householder_qr.py
   :language: python
   :pyobject: householder_vector
   :linenos:
   :caption: householder_qr.py（ハウスホルダーベクトル）

ハウスホルダー変換による QR 分解
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

:math:`m \times n` 行列 :math:`A`\ （:math:`m \ge n`）の第 1 列に :math:`H_1` をかけると、第 1 列の対角より下が 0 になる。次に、第 2 行以下・第 2 列以降の部分行列の第 1 列に同じ操作を行う :math:`H_2`\ （左上の 1 行 1 列は単位行列）をかける。これを繰り返すと

.. math::

   H_n \cdots H_2 H_1 A = R \quad \Longrightarrow \quad A = QR, \quad Q = H_1 H_2 \cdots H_n

となる（各 :math:`H_k` は対称な直交行列なので逆行列は自分自身）。実装では :math:`H_k` を行列として作らず、:math:`H\bm{y} = \bm{y} - \bm{v}(2\bm{v}^{\mathrm{T}}\bm{y}/\bm{v}^{\mathrm{T}}\bm{v})` の形で部分行列に作用させる。こうすると 1 段あたりの手間は部分行列の大きさに比例し、全体の計算量は約 :math:`2mn^2 - 2n^3/3` 回の浮動小数点演算になる。

.. literalinclude:: ../examples/ch07_eigenvalues/householder_qr.py
   :language: python
   :pyobject: householder_qr
   :linenos:
   :caption: householder_qr.py（ハウスホルダー変換による QR 分解）

:download:`householder_qr.py をダウンロード <../examples/ch07_eigenvalues/householder_qr.py>`

実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/householder_qr.txt
   :language: text

最初の例では :math:`\bm{x} = (3, 1, 5, 1)`\ （:math:`\|\bm{x}\| = 6`）が :math:`(-6, 0, 0, 0)` に移っている。乱数行列の QR 分解では、:math:`A - QR` も :math:`Q^{\mathrm{T}}Q - I` も計算機イプシロン程度で、``numpy.linalg.qr`` の :math:`R` の対角成分と一致した（一般には QR 分解は行の符号の選び方の分だけ一意でないので、符号が異なることもある）。最後の表は、悪条件なヒルベルト行列で直交性を比べたものである。古典的グラム・シュミット法では、条件数が大きくなるにつれて :math:`\|Q^{\mathrm{T}}Q - I\|_2` が増え、:math:`n \ge 8` では :math:`Q` の列はもはや直交していない（誤差が 1 以上）。ハウスホルダー変換では、条件数が :math:`10^{16}` に達しても直交性は計算機イプシロンの数倍に保たれる。ハウスホルダー変換は直交行列をかけるだけなので、誤差が拡大されない。これが、固有値計算や最小二乗法でハウスホルダー変換が使われる理由である。

.. _ch07-qr-algorithm:

QR 法の考え方
-------------

相似変換と QR 法
^^^^^^^^^^^^^^^^

正則な行列 :math:`S` による\ **相似変換** :math:`S^{-1}AS` は固有値を変えない。固有値が読み取れる形（三角行列や対角行列）まで相似変換で :math:`A` を変形できれば、固有値が求まる。直交行列 :math:`Q` による相似変換 :math:`Q^{\mathrm{T}}AQ` は、対称性を保ち、誤差を拡大しないので数値計算に適している。**QR 法**\ （QR algorithm）は、次の操作を繰り返す。

.. math::
   :label: eq-ch07-qr

   A_0 = A, \quad A_k = Q_k R_k \ (\text{QR decomposition}), \quad A_{k+1} = R_k Q_k

:math:`R_k = Q_k^{\mathrm{T}}A_k` なので :math:`A_{k+1} = Q_k^{\mathrm{T}}A_kQ_k` であり、:math:`A_k` はすべて :math:`A` と相似である。固有値の絶対値がすべて異なる対称行列なら、:math:`A_k` は対角行列に収束し、対角成分に固有値が絶対値の大きい順に並ぶ。副対角成分 :math:`a^{(k)}_{i+1,i}` は :math:`|\lambda_{i+1}/\lambda_i|^k` に比例して 0 に近づく。この収束の仕方はべき乗法とよく似ている。実際、:math:`Q_0Q_1\cdots Q_{k-1}` の列は、:math:`n` 本のベクトルに同時にべき乗法を適用し、毎回グラム・シュミット法で互いに直交化したもの（同時反復法）と一致する。第 1 列はべき乗法で :math:`\bm{v}_1` に、第 2 列は :math:`\bm{v}_1` と直交する空間でのべき乗法で :math:`\bm{v}_2` に、という具合に収束していく。

固有値 6, 5, 4, 3, 2, 1 の :math:`6 \times 6` 対称行列で確かめる。

.. literalinclude:: ../examples/ch07_eigenvalues/qr_algorithm.py
   :language: python
   :pyobject: qr_unshifted
   :linenos:
   :caption: qr_algorithm.py（シフトなし QR 法）

.. figure:: _generated/images/fig_ch07_qr_matrix.png
   :name: fig-ch07-qr-matrix
   :width: 100%

   QR 法による行列の変化（成分の絶対値、対数目盛）。左から元の行列、三重対角化後、QR 法 10 回後、50 回後

:numref:`fig-ch07-qr-matrix` の右の 2 つが QR 法の途中の行列である（ここでは次に述べる三重対角化をした行列から始めている）。50 回後には副対角成分がほぼ消え、対角成分が固有値になっている。:numref:`fig-ch07-qr-convergence` の左は副対角成分の推移で、破線の :math:`|\lambda_{i+1}/\lambda_i|^k` とよく合っている。比が :math:`5/6` の :math:`a_{21}` が最も遅く、計算機イプシロン程度になるまでに約 200 回かかる。シフトなしの QR 法は、べき乗法と同じく、近い固有値があると非常に遅い。

ヘッセンベルグ化
^^^^^^^^^^^^^^^^

QR 法を密行列にそのまま適用すると、1 回の QR 分解に :math:`O(n^3)` の手間がかかり、それを多数回繰り返すことになる。そこで、まず相似変換で\ **上ヘッセンベルグ行列**\ （副対角より下が 0、つまり :math:`i > j + 1` で :math:`a_{ij} = 0`）に変形しておく。ハウスホルダー変換を左から :math:`P_k` として、右から同じ :math:`P_k` としてかける（:math:`P_kAP_k`、:math:`P_k^{-1} = P_k`）と、第 :math:`k` 列の副対角より下を 0 にできる。:math:`P_k` は第 :math:`k+1` 行以降にしか作用しないように選ぶので、右からかけても第 :math:`k` 列の 0 は壊れない（三角行列まで消そうとすると、右からかけたときに壊れてしまう。上三角行列への相似変換が有限回でできないのは、固有値を有限回の演算で求められないことと整合する）。

.. literalinclude:: ../examples/ch07_eigenvalues/qr_algorithm.py
   :language: python
   :pyobject: hessenberg_reduction
   :linenos:
   :caption: qr_algorithm.py（ハウスホルダー変換によるヘッセンベルグ化）

ヘッセンベルグ化の手間は :math:`O(n^3)` だが、1 回だけでよい。上ヘッセンベルグ行列は QR 法の 1 回の操作で形が保たれ、そのうえ QR 分解をギブンス回転（2 行だけに作用する回転）で :math:`O(n^2)` の手間で計算できる。さらに、**対称行列をヘッセンベルグ化すると三重対角行列になり**、QR 法の 1 回の手間は :math:`O(n)` まで下がる。サンプルの実行結果の先頭に、三重対角化した行列を示す。

.. literalinclude:: _generated/outputs/qr_algorithm.txt
   :language: text

シフトと減次
^^^^^^^^^^^^

収束を速めるには、逆反復法と同じくシフトを使う。

.. math::
   :label: eq-ch07-shifted-qr

   A_k - \mu_k I = Q_kR_k, \quad A_{k+1} = R_kQ_k + \mu_k I

これも :math:`A_{k+1} = Q_k^{\mathrm{T}}A_kQ_k` を満たす相似変換である。シフトを使うと、右下の副対角成分 :math:`a^{(k)}_{n,n-1}` は 1 回あたりおよそ :math:`|\lambda_n - \mu|/|\lambda_{n-1} - \mu|` 倍になる（:math:`\lambda_n` は :math:`\mu` に最も近い固有値）。対称行列では、:math:`(A_k - \mu I)^{-1} = R_k^{-1}Q_k^{\mathrm{T}} = Q_kR_k^{-\mathrm{T}}` で :math:`R_k^{-\mathrm{T}}` が下三角行列であることから、:math:`(A_k - \mu I)^{-1}\bm{e}_n` は :math:`Q_k` の最後の列に比例する。つまり、シフト付き QR 法の 1 回は、最後の座標について見るとシフト :math:`\mu` の逆反復法を 1 回行ったことに相当する。したがって、シフトをうまく選べば逆反復法やレイリー商反復と同じ速い収束が得られる。

シフトとして右下の対角成分 :math:`\mu_k = a^{(k)}_{nn}` を使うと、対称行列では 3 次収束する（レイリー商反復に対応する）。ただし、これは失敗することがある。例えば :math:`B = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}` では :math:`\mu = 0` となり、:math:`B` 自身が直交行列なので :math:`Q = B`、:math:`R = I`、:math:`RQ = B` と何も変わらない（実行結果の最後の 3 行）。そこで、右下の :math:`2 \times 2` の部分行列の固有値のうち :math:`a_{nn}` に近いほうをシフトにする\ **ウィルキンソンのシフト**\ （Wilkinson shift）を使う。対称な三重対角行列では、ウィルキンソンのシフトの QR 法は必ず収束し、通常は 3 次収束することが知られている。

.. literalinclude:: ../examples/ch07_eigenvalues/qr_algorithm.py
   :language: python
   :pyobject: wilkinson_shift
   :linenos:
   :caption: qr_algorithm.py（ウィルキンソンのシフト）

右下の副対角成分が十分小さくなったら 0 とみなし、:math:`a_{nn}` を固有値として取り出して、最後の行と列を除いた :math:`(n-1) \times (n-1)` の行列で続ける。これを\ **減次**\ （デフレーション、deflation）という。

.. literalinclude:: ../examples/ch07_eigenvalues/qr_algorithm.py
   :language: python
   :pyobject: qr_shifted_symmetric
   :linenos:
   :caption: qr_algorithm.py（シフト付き QR 法と減次）

:download:`qr_algorithm.py をダウンロード <../examples/ch07_eigenvalues/qr_algorithm.py>`

.. figure:: _generated/images/fig_ch07_qr_convergence.svg
   :name: fig-ch07-qr-convergence
   :width: 100%

   シフトなし QR 法の副対角成分（左）と、ウィルキンソンのシフト付き QR 法の右下の副対角成分（右、縦線は減次した位置）

実行結果のとおり、ウィルキンソンのシフト付き QR 法は、6 個の固有値を合計 11 回の反復で求めた。シフトなしで約 200 回かかったのと比べると劇的な改善である。:numref:`fig-ch07-qr-convergence` の右では、右下の副対角成分が :math:`10^{-1} \to 10^{-3} \to 10^{-10}` のように急速に（3 次収束で）減り、減次のたびにまた大きな値から始まっている。固有値は大きさの順ではなく、シフトに近いものから求まる。結果は ``numpy.linalg.eigvalsh`` と :math:`3 \times 10^{-15}` 以内で一致した。

実用の QR 法では、1 つの固有値あたり平均 2〜3 回程度の反復で済むので、全体の計算量は最初のヘッセンベルグ化（三重対角化）の :math:`O(n^3)` が支配的になる。固有ベクトルも必要な場合は、各段の直交行列を累積するので手間がさらに増える。非対称の実行列では、複素共役な固有値の対を実数演算のまま扱うために、2 つのシフトを組み合わせるフランシスの二重シフト QR 法が使われ、最終的に :math:`2 \times 2` のブロックを含む準上三角行列（実シューア形式）に収束する。本章のサンプルは QR 分解を毎回 :math:`O(n^3)` で計算する教育用の実装であり、ギブンス回転や陰的シフトといった実用上の工夫は省いている。

.. _ch07-library:

対称行列と非対称行列の固有値（NumPy）
-------------------------------------

実務では、LAPACK を呼び出す NumPy・SciPy の関数を使う。密行列の固有値問題では、行列が対称かどうかで関数を使い分ける。

.. list-table:: 密行列の固有値計算の関数
   :name: tab-ch07-functions
   :header-rows: 1
   :widths: 32 68

   * - 関数
     - 内容
   * - ``numpy.linalg.eigh(A)``
     - 対称（エルミート）行列。固有値は実数で昇順、固有ベクトルは正規直交。下三角部分だけを参照する（``UPLO`` 引数）
   * - ``numpy.linalg.eigvalsh(A)``
     - 対称行列の固有値だけ（固有ベクトルを計算しない分速い）
   * - ``numpy.linalg.eig(A)``
     - 一般の正方行列。固有値は一般に複素数で、順序は決まっていない。固有ベクトルは正規直交とは限らない
   * - ``scipy.linalg.eigh(A, B)``
     - 一般化固有値問題 :math:`A\bm{v} = \lambda B\bm{v}`\ （:math:`A` 対称、:math:`B` 対称正定値）。``subset_by_index`` で一部の固有値だけを求められる
   * - ``scipy.linalg.eig(A, B)``
     - 一般の一般化固有値問題

対称行列には必ず ``eigh`` を使う。``eig`` でも計算はできるが、遅いうえに、丸め誤差で固有値にわずかな虚部が付いたり、固有ベクトルの直交性が保証されなかったりする。``eigh`` は三重対角化の後、QR 法や分割統治法などの対称行列専用の方法を使い、すべての固有値と固有ベクトルを :math:`O(n^3)` で求める。

非対称行列では、固有値の条件にも注意が必要である。対称行列では、行列の誤差 :math:`E` による固有値の変化は :math:`\|E\|_2` 以下だった。非対称行列でも :math:`A = V\Lambda V^{-1}` と対角化できるなら、固有値の変化は :math:`\cond_2(V)\|E\|_2` 以下になる（バウアー・ファイクの定理）。固有ベクトルが平行に近い（:math:`\cond_2(V)` が大きい）行列では、固有値は行列の小さな誤差で大きく動く。極端な例として、対角成分が 0 で、すぐ上の副対角が 1 の :math:`n \times n` のジョルダン細胞 :math:`J` の左下に :math:`\delta` を加えると、固有値は 0 から :math:`|\delta|^{1/n}` 程度まで動く（:math:`n = 10`、:math:`\delta = 10^{-10}` なら 0.1）。これは :ref:`4 章 <ch04>`\ の重根の条件数と同じ現象である。非対称行列の固有値を計算したら、その固有値が問題の誤差に対してどの程度信頼できるかを意識する必要がある。

.. _ch07-sparse:

大規模疎行列の固有値
--------------------

偏微分方程式の離散化で得られる大規模な疎行列では、すべての固有値を求めることは不可能だし、必要もない。必要なのは、最も低い数個の固有振動数のように、一部の固有値だけである。``eigh`` のように密行列として扱うと、記憶容量が :math:`O(N^2)`、計算量が :math:`O(N^3)` になってしまう。

疎行列向けの ``scipy.sparse.linalg.eigsh``\ （対称行列用、非対称行列には ``eigs``）は、ARPACK というライブラリを使い、行列とベクトルの積だけで一部の固有値を求める。その中身はランチョス法（非対称行列ではアーノルディ法）と呼ばれる方法で、:ref:`6 章 <ch06>`\ の共役勾配法や GMRES 法と同じクリロフ部分空間 :math:`\mathcal{K}_k(A, \bm{x}_0)` の中で固有値の近似を求める。べき乗法が最後のベクトル :math:`A^{k}\bm{x}_0` だけを使うのに対し、クリロフ部分空間全体を使うので、ずっと速く端の固有値に収束する。

``eigsh`` で求める固有値は引数 ``which`` で指定する。既定の ``"LM"`` は絶対値が最大のもの、``"LA"`` と ``"SA"`` は代数的に最大・最小のものである。クリロフ部分空間の方法は固有値の分布の端にある、ほかから離れた固有値ほど速く求まる。ラプラシアンの差分行列のように、最小固有値の近くに固有値が密集している場合、``which="SA"`` では収束が遅い。そこで、逆反復法と同じ考え方で、:math:`(A - \sigma I)^{-1}` の絶対値が最大の固有値を求める\ **シフト・インバート法**\ を使う。``sigma`` を指定すると ``eigsh`` は :math:`A - \sigma I` を内部で疎行列の LU 分解し、:math:`\sigma` に近い固有値を求める（``which="LM"`` のまま、変換後の行列での指定になる）。

.. literalinclude:: ../examples/ch07_eigenvalues/sparse_eigsh.py
   :language: python
   :pyobject: lowest_modes
   :linenos:
   :caption: sparse_eigsh.py（シフト・インバート法で 0 に近い固有値を求める）

:download:`sparse_eigsh.py をダウンロード <../examples/ch07_eigenvalues/sparse_eigsh.py>`

サンプルでは、長方形 :math:`(0, 1) \times (0, 2/3)` の膜の振動 :math:`-\Delta u = \lambda u`\ （境界で :math:`u = 0`）を、:ref:`6 章 <ch06>`\ と同じ 5 点差分（:math:`h = 1/60`、未知数 2301）で離散化し、小さいほうから 6 個の固有値を求めた。

.. literalinclude:: _generated/outputs/sparse_eigsh.txt
   :language: text

``eigsh`` の結果は、差分行列の固有値の公式（:ref:`6 章 <ch06>`\ の式 :eq:`eq-ch06-eigs` を長方形に拡張したもの）と :math:`10^{-13}` 程度で一致している。微分方程式の固有値 :math:`\pi^2(j^2 + (3k/2)^2)` との差は離散化の誤差で、高い固有値ほど大きい。高い振動モードほど格子で表しにくいので、差分法で信頼できるのは低いほうの固有値である。:numref:`fig-ch07-membrane-modes` は、求めた固有ベクトルを膜の形として描いたものである。モードの番号が上がるにつれて節（白い線）が増えていく。

.. figure:: _generated/images/fig_ch07_membrane_modes.png
   :name: fig-ch07-membrane-modes
   :width: 95%

   ``eigsh`` で求めた長方形の膜の低い固有モード

.. _ch07-vibration:

応用例：ばね・質点系の固有振動モード
------------------------------------

最後に、両端を壁に固定した 1 次元のばね・質点系の固有振動を求める。質点 :math:`i`\ （質量 :math:`m_i`、変位 :math:`x_i`）は左右のばね（ばね定数 :math:`k_i, k_{i+1}`）から力を受けるので、運動方程式は

.. math::

   m_i\ddot{x}_i = -k_i(x_i - x_{i-1}) + k_{i+1}(x_{i+1} - x_i), \quad x_0 = x_{N+1} = 0

となる。行列で書くと :math:`M\ddot{\bm{x}} + K\bm{x} = \bm{0}` で、:math:`M = \diag(m_1, \dots, m_N)`、:math:`K` は対角成分 :math:`k_i + k_{i+1}`、非対角成分 :math:`-k_{i+1}` の対称な三重対角行列（正定値）である。:math:`\bm{x}(t) = \bm{v}\cos(\omega t)` を代入すると、一般化固有値問題

.. math::
   :label: eq-ch07-generalized

   K\bm{v} = \omega^2 M\bm{v}

が得られる。:math:`M` は対称正定値なので、コレスキー分解 :math:`M = LL^{\mathrm{T}}`\ （:ref:`5 章 <ch05>`）を使って :math:`\bm{w} = L^{\mathrm{T}}\bm{v}` とおけば、対称行列の標準的な固有値問題 :math:`(L^{-1}KL^{-\mathrm{T}})\bm{w} = \omega^2\bm{w}` に変換できる。:math:`M^{-1}K` を作ると対称性が失われるので、この変換を使う。``scipy.linalg.eigh(K, M)`` は内部でこの変換を行い、固有値 :math:`\omega^2` を昇順に、固有ベクトルを :math:`V^{\mathrm{T}}MV = I`\ （:math:`M` に関して正規直交）となるように正規化して返す。

.. literalinclude:: ../examples/ch07_eigenvalues/vibration_modes.py
   :language: python
   :pyobject: chain_matrices
   :linenos:
   :caption: vibration_modes.py（剛性行列と質量行列）

.. literalinclude:: ../examples/ch07_eigenvalues/vibration_modes.py
   :language: python
   :pyobject: natural_modes
   :linenos:
   :caption: vibration_modes.py（一般化固有値問題の求解）

:download:`vibration_modes.py をダウンロード <../examples/ch07_eigenvalues/vibration_modes.py>`

質量とばね定数がすべて等しい（:math:`m_i = m`、:math:`k_i = k`）場合、固有角振動数は :math:`\omega_j = 2\sqrt{k/m}\,\sin\left(j\pi/(2(N+1))\right)` と厳密に分かっている。:math:`K` は :ref:`6 章 <ch06>`\ の 1 次元の差分行列 :math:`T` の :math:`k` 倍で、固有ベクトルは :math:`\sin` の形をしている。実行結果の前半はこれとの比較で、:math:`10^{-16}` 程度で一致する。後半は、中央の質点だけが 4 倍重い 5 質点の系である。

.. literalinclude:: _generated/outputs/vibration_modes.txt
   :language: text

.. figure:: _generated/images/fig_ch07_spring_modes.svg
   :name: fig-ch07-spring-modes
   :width: 100%

   一様な系の固有角振動数と理論値（左）、中央の質点が重い系の固有モード（右）

:numref:`fig-ch07-spring-modes` の右に固有モードを示す。最も低いモード（:math:`\omega_1`）では全体が同じ向きに動き、モードの番号が上がるにつれて向きの反転（節）が増える。系が左右対称なので、モードは左右対称なもの（1, 3, 5 番目）と反対称なもの（2, 4 番目）に分かれる。反対称なモードでは中央の重い質点が動かない（変位 0）ので、その質量はモードの振動数に影響しない。一方、対称なモードでは重い質点が動き、振動数が下がる。固有ベクトルの符号は任意（:math:`\bm{v}` も :math:`-\bm{v}` も固有ベクトル）なので、表示では左端の質点の変位が正になるようにそろえた。:math:`V^{\mathrm{T}}MV = I` と :math:`V^{\mathrm{T}}KV = \diag(\omega^2)` が丸め誤差の範囲で成り立つことも確かめた。これらは、任意の運動が固有モードの重ね合わせに分解でき、各モードが独立に振動すること（モード解析）の基礎になっている。

大規模な構造物の振動解析では、有限要素法で離散化した :math:`K, M` は大規模な疎行列になり、必要なのは低いほうの数個から数十個の固有振動数だけである。その場合は ``scipy.sparse.linalg.eigsh(K, k=6, M=M, sigma=0)`` のように、一般化固有値問題に対してもシフト・インバート法を使える。密行列で一部だけ欲しい場合は、``scipy.linalg.eigh(K, M, subset_by_index=[0, 1])`` のように番号の範囲を指定できる（実行結果の最後の行）。

.. _ch07-summary:

まとめ
------

- 固有値は固有多項式の根として求めるのではなく、反復法で求める。対称行列の固有値は良条件だが、非対称行列の固有値は行列の誤差に敏感なことがある。
- べき乗法は絶対値が最大の固有値を求め、収束率は :math:`|\lambda_2/\lambda_1|`\ （対称行列のレイリー商では :math:`|\lambda_2/\lambda_1|^2`）である。逆反復法は :math:`(A - \sigma I)^{-1}` にべき乗法を適用して :math:`\sigma` に近い固有値を求め、レイリー商反復はシフトを毎回更新して対称行列で 3 次収束する。
- ハウスホルダー変換は鏡映を表す対称な直交行列で、これを順にかけて QR 分解を計算する。直交行列だけを使うので誤差が拡大されず、グラム・シュミット法よりも直交性がよく保たれる。符号は桁落ちを避けるように選ぶ。
- QR 法は :math:`A_k = Q_kR_k`、:math:`A_{k+1} = R_kQ_k` の相似変換を繰り返す。実用上は、ヘッセンベルグ化（対称なら三重対角化）で 1 回の手間を下げ、ウィルキンソンのシフトと減次で 1 固有値あたり数回の反復に抑える。
- 密行列では、対称行列に ``numpy.linalg.eigh``、一般の行列に ``eig``、一般化固有値問題に ``scipy.linalg.eigh(K, M)`` を使う。大規模疎行列の一部の固有値は ``scipy.sparse.linalg.eigsh`` で求め、小さい固有値はシフト・インバート法（``sigma``）で求める。
- ばね・質点系の振動は一般化固有値問題 :math:`K\bm{v} = \omega^2M\bm{v}` になり、固有ベクトルは :math:`M` に関して直交する。

.. _ch07-exercises:

確認問題
--------

.. _ex-ch07-1:

**問 7.1**\ （計算・導出）固有値が 10, 9, 5, 3, 2, 1 の対称行列に、:math:`A - \sigma I` へのべき乗法（シフト付きべき乗法）を適用して固有値 10 を求めたい。収束率を :math:`\sigma` の関数として求め、収束率を最小にする :math:`\sigma` とそのときの収束率を求めよ。また、逆反復法と比べてこの方法の限界を述べよ。:ref:`→ 解答 <ans-ch07-1>`

.. _ex-ch07-2:

**問 7.2**\ （計算・導出）ハウスホルダー行列 :math:`H = I - 2\bm{v}\bm{v}^{\mathrm{T}}/\bm{v}^{\mathrm{T}}\bm{v}` が対称な直交行列であることを示せ。また、:math:`\bm{v} = \bm{x} + \sign(x_1)\|\bm{x}\|\bm{e}_1` のとき :math:`H\bm{x} = -\sign(x_1)\|\bm{x}\|\bm{e}_1` となることを示し、符号を逆に選んだ場合に :math:`\bm{x} = (1, 10^{-9})` で何が起こるかを説明せよ。:ref:`→ 解答 <ans-ch07-2>`

.. _ex-ch07-3:

**問 7.3**\ （考察）QR 法の前にヘッセンベルグ化を行う理由を、計算量の観点から説明せよ。また、上ヘッセンベルグ行列 :math:`A_k` に QR 法の操作を 1 回行った :math:`A_{k+1} = R_kQ_k` も上ヘッセンベルグ行列であることを説明せよ。:ref:`→ 解答 <ans-ch07-3>`

.. _ex-ch07-4:

**問 7.4**\ （考察）行列 :math:`B = \begin{pmatrix} 0 & 1 \\ 1 & 0 \end{pmatrix}` に、右下の対角成分をシフトとする QR 法を適用すると、行列がまったく変化しない。その理由を説明せよ。また、ウィルキンソンのシフトを使うと 1 回で収束する理由を説明せよ。:ref:`→ 解答 <ans-ch07-4>`

.. _ex-ch07-5:

**問 7.5**\ （実装）対称行列の固有ベクトル :math:`\bm{v}_1` に、それと直交する方向の大きさ :math:`\varepsilon` の摂動を加えたベクトルのレイリー商を計算し、固有値との差が :math:`\varepsilon^2` に比例することを確かめよ。また、非対称行列の右固有ベクトルで同じ実験を行い、差が :math:`\varepsilon` に比例することを確かめよ。:ref:`→ 解答 <ans-ch07-5>`

.. _ex-ch07-6:

**問 7.6**\ （実装）壁につながっていない（両端が自由な）ばね・質点系（質量 1, 2, 1, 3、ばね定数 1, 2, 1）の固有角振動数と固有モードを ``scipy.linalg.eigh(K, M)`` で求めよ。固有値 0 のモードが何を表すかを説明し、ほかのモードが満たす性質を調べよ。:ref:`→ 解答 <ans-ch07-6>`
