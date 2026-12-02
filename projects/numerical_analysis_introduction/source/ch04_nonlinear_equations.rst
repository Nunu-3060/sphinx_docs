.. _ch04:

非線形方程式
============

この章では、方程式 :math:`f(x) = 0` の解を数値的に求める方法を学ぶ。:math:`x^5 - x - 1 = 0` や :math:`x = \cos x` のように、解を式で書き表せない方程式は工学のいたるところに現れる。例えば、陰解法で常微分方程式を解くとき（:ref:`12 章 <ch12>`）、境界値問題をシューティング法で解くとき（:ref:`13 章 <ch13>`）、最適化で勾配が 0 になる点を探すとき（:ref:`15 章 <ch15>`）は、いずれも非線形方程式を解く必要がある。本章では、確実だが遅い二分法、収束条件が分かりやすい不動点反復、速いが初期値に敏感なニュートン法、導関数を使わない割線法とブレント法を順に扱い、それぞれの収束の速さを :ref:`3 章 <ch03>`\ で定義した収束次数で比べる。さらに、ニュートン法が失敗する例と複素平面での吸引領域、多項式の根、多変数の方程式、SciPy での解き方を説明する。

.. _ch04-setting:

問題の設定と解の存在
--------------------

連続な関数 :math:`f: \mathbb{R} \to \mathbb{R}` について、:math:`f(x^*) = 0` を満たす :math:`x^*` を方程式の\ **解**\ （関数の\ **零点**、多項式なら\ **根**）という。一般の非線形方程式の解は有限回の四則演算と根号で書けるとは限らないので、数値解法では近似値の列 :math:`x_0, x_1, x_2, \dots` を作り、:math:`x_k \to x^*` となることを目指す。これを\ **反復法**\ という。反復法を設計するときに考えるべきことは、(1) 解が存在するか、(2) 近似値の列が収束するか、(3) どのくらい速く収束するか、(4) いつ反復を止めるか、の 4 点である。

解の存在を保証する最も基本的な道具は\ **中間値の定理**\ である。:math:`f` が区間 :math:`[a, b]` で連続で、:math:`f(a)` と :math:`f(b)` の符号が異なる（:math:`f(a) f(b) < 0`）ならば、:math:`f(x^*) = 0` となる :math:`x^*` が開区間 :math:`(a, b)` に少なくとも 1 つ存在する。符号が変わる区間を\ **囲い込み区間**\ （bracket）と呼ぶ。囲い込み区間が分かっていれば、次節の二分法で必ず解に近づける。ただし、中間値の定理は解の個数については何も言わない。区間内に解が 3 個あっても符号は変わるし、:math:`f(x) = (x - 1)^2` のように解で符号が変わらない場合（偶数重の根）は囲い込み区間を作れない。

解を数値的に求めるときには、解そのものの\ **条件数**\ （:ref:`3 章 <ch03>`）も意識しておく必要がある。:math:`f` の値に大きさ :math:`\delta` の誤差（丸め誤差や測定誤差）が加わり、:math:`f(x) + \delta = 0` を解いたとする。解のずれを :math:`\Delta x` とすると、テイラー展開 :math:`f(x^* + \Delta x) \approx f'(x^*) \Delta x` から

.. math::
   :label: eq-ch04-root-condition

   |\Delta x| \approx \frac{|\delta|}{|f'(x^*)|}

となる。つまり、解の近くで :math:`f` のグラフが寝ている（:math:`|f'(x^*)|` が小さい）ほど、関数値のわずかな誤差で解が大きくずれる。特に :math:`f'(x^*) = 0` となる\ **重根**\ では、:math:`m` 重根の近くで :math:`f(x) \approx c (x - x^*)^m` なので :math:`|\Delta x| \approx (|\delta| / |c|)^{1/m}` となり、関数値を :math:`\eps` 程度の相対誤差で計算できても、解は :math:`\eps^{1/m}` 程度（2 重根なら約 8 桁）しか決まらない。これはアルゴリズムの良し悪しではなく問題そのものの性質（悪条件）である。

式 :eq:`eq-ch04-root-condition` は停止条件を考えるときにも役立つ。近似値 :math:`x_k` での\ **残差** :math:`|f(x_k)|` が小さくても、:math:`|f'(x^*)|` が小さければ誤差 :math:`|x_k - x^*| \approx |f(x_k)| / |f'(x^*)|` は大きいことがある。残差と誤差の違いは :ref:`3 章 <ch03>`\ で説明した。本章の実装では、近似値の変化量 :math:`|x_{k+1} - x_k|` が十分小さくなったら止める方法を主に使う。

.. _ch04-bisection:

二分法
------

**二分法**\ （bisection method）は、囲い込み区間を半分ずつ狭めていく方法である。区間 :math:`[a, b]` で :math:`f(a)` と :math:`f(b)` の符号が異なるとき、中点 :math:`c = (a + b) / 2` での符号を調べ、:math:`f(a)` と :math:`f(c)` の符号が異なれば :math:`[a, c]` を、そうでなければ :math:`[c, b]` を新しい区間とする。どちらの場合も新しい区間は再び囲い込み区間になっているので、解は常に区間の中にある。:numref:`fig-ch04-bisection` は :math:`f(x) = x^2 - 2` に区間 :math:`[1, 2]` から二分法を適用した様子である。

.. figure:: _generated/images/fig_ch04_bisection.svg
   :name: fig-ch04-bisection
   :width: 90%

   二分法の区間の縮小（:math:`f(x) = x^2 - 2`、初期区間 :math:`[1, 2]`）

二分法の実装は次のとおりである。中点を ``(a + b) / 2`` ではなく ``a + (b - a) / 2`` で計算し、符号の判定に積 ``fa * fc`` を使わないのは、それぞれ区間が非常に狭いときに中点が区間の外に出ること、関数値が小さいときに積がアンダーフローして 0 になることを避けるためである。

.. literalinclude:: ../examples/ch04_nonlinear_equations/bisection.py
   :language: python
   :pyobject: bisection
   :linenos:
   :caption: bisection.py（二分法）

:download:`bisection.py をダウンロード <../examples/ch04_nonlinear_equations/bisection.py>`

二分法の誤差は簡単に評価できる。初期区間の幅を :math:`b - a` とすると、:math:`k` 回目の中点 :math:`c_k` を計算する時点の区間の幅は :math:`(b - a) / 2^{k-1}` であり、解はその区間の中にあるので

.. math::
   :label: eq-ch04-bisection-error

   |c_k - x^*| \le \frac{b - a}{2^k}

が成り立つ。誤差の上界が 1 回ごとに半分になるので、二分法は **1 次収束**\ （縮小率 :math:`1/2`）である。式 :eq:`eq-ch04-bisection-error` から、誤差を :math:`\tau` 以下にするのに必要な反復回数は :math:`k \ge \log_2((b - a)/\tau)` と事前に分かる。:math:`b - a = 1`、:math:`\tau = 10^{-10}` なら :math:`\log_2 10^{10} \approx 33.2` なので 34 回である。実行結果は次のとおりで、確かに 34 回で停止している。

.. literalinclude:: _generated/outputs/bisection.txt
   :language: text

この結果からは、二分法の性質がもう 1 つ読み取れる。誤差の上界（右端の列）は単調に半分になるが、実際の誤差は単調には減らない。7 回目の中点 1.4140625 は偶然 :math:`\sqrt{2}` に近く誤差が :math:`1.5 \times 10^{-4}` まで下がるが、8 回目には :math:`3.8 \times 10^{-3}` に増えている。二分法は :math:`f` の符号しか使わず、値の大きさの情報を捨てているためである。

二分法の長所は、囲い込み区間さえあれば連続関数に対して\ **必ず収束する**\ ことと、必要な反復回数が事前に分かることである。短所は収束が遅いこと（倍精度の限界まで 50 回程度かかる）、符号の変わらない偶数重の根を求められないこと、多変数に拡張できないことである。後で述べるブレント法は、二分法の確実さを保ちながら速さを改善した方法である。

.. _ch04-fixed-point:

不動点反復
----------

方程式 :math:`f(x) = 0` を :math:`x = g(x)` の形に書き換え、

.. math::
   :label: eq-ch04-fixed-point

   x_{k+1} = g(x_k)

と反復する方法を\ **不動点反復**\ （fixed-point iteration）という。:math:`x^* = g(x^*)` を満たす点を :math:`g` の\ **不動点**\ と呼ぶ。:math:`x = \cos x` はそのままこの形をしており、電卓で cos を押し続けると約 0.739 に落ち着くことはよく知られている。同じ方程式でも書き換え方は無数にあり、例えば :math:`x^2 - 2 = 0` は :math:`x = 2/x`、:math:`x = x - (x^2 - 2)/2`、:math:`x = x + (x^2 - 2)` などと書き換えられる。どの書き換えが収束するかを決めるのが、不動点での導関数 :math:`g'(x^*)` である。

誤差 :math:`e_k = x_k - x^*` の変化を調べる。:math:`x_{k+1} - x^* = g(x_k) - g(x^*)` に平均値の定理を使うと、:math:`x_k` と :math:`x^*` の間のある :math:`\xi_k` について

.. math::
   :label: eq-ch04-fixed-point-error

   e_{k+1} = g'(\xi_k)\, e_k

となる。:math:`x_k \to x^*` なら :math:`\xi_k \to x^*` なので、十分に解に近いところでは :math:`e_{k+1} \approx g'(x^*) e_k` である。したがって :math:`|g'(x^*)| < 1` なら誤差は 1 回ごとにほぼ :math:`|g'(x^*)|` 倍になって 1 次収束し、:math:`|g'(x^*)| > 1` なら解の近くから出発しても離れていく。:math:`g'(x^*)` が負のときは誤差の符号が毎回反転し、近似値は解の両側を交互に行き来する。

区間全体での収束を保証するのが\ **縮小写像の原理**\ （バナッハの不動点定理）である。:math:`g` が閉区間 :math:`I` を :math:`I` 自身に写し、ある :math:`L < 1` について :math:`I` 上で :math:`|g'(x)| \le L` が成り立つ（このとき :math:`g` を縮小写像という）ならば、:math:`I` の中に不動点がただ 1 つ存在し、:math:`I` のどの点から出発しても不動点反復はそこへ収束する。さらに誤差は

.. math::
   :label: eq-ch04-contraction

   |x_k - x^*| \le \frac{L^k}{1 - L} |x_1 - x_0|

で抑えられる。この式は :math:`L` が 1 に近いと収束が遅く、また連続する近似値の差 :math:`|x_{k+1} - x_k|` が小さくても誤差がその :math:`1/(1 - L)` 倍程度まで大きい可能性があることを示している。

:numref:`fig-ch04-fixed-point` は不動点反復の様子を\ **くもの巣図**\ （cobweb plot）で描いたものである。点 :math:`(x_k, x_k)` から縦に :math:`y = g(x)` まで進むと高さが :math:`x_{k+1}` になり、そこから横に :math:`y = x` まで進むと次の点 :math:`(x_{k+1}, x_{k+1})` に着く。左の :math:`g(x) = \cos x` では :math:`g'(x^*) = -\sin x^* \approx -0.674` なので渦を巻きながら収束し、右の :math:`g(x) = x + x^2 - 2` では :math:`g'(\sqrt{2}) = 1 + 2\sqrt{2} \approx 3.83` なので階段状に離れていく。

.. figure:: _generated/images/fig_ch04_fixed_point.svg
   :name: fig-ch04-fixed-point
   :width: 90%

   不動点反復のくもの巣図（左: 収束する例、右: 発散する例）

不動点反復の実装は短い。発散したときに無限に計算を続けないよう、値が有限でなくなったら打ち切る。

.. literalinclude:: ../examples/ch04_nonlinear_equations/fixed_point.py
   :language: python
   :pyobject: fixed_point
   :linenos:
   :caption: fixed_point.py（不動点反復）

:download:`fixed_point.py をダウンロード <../examples/ch04_nonlinear_equations/fixed_point.py>`

:math:`x = \cos x` と、:math:`x^2 - 2 = 0` の 3 通りの書き換えを試した結果を示す。

.. literalinclude:: _generated/outputs/fixed_point.txt
   :language: text

:math:`x = \cos x` では誤差の比 :math:`e_k / e_{k-1}` が :math:`|g'(x^*)| = 0.6736` に近づいており、式 :eq:`eq-ch04-fixed-point-error` のとおり 1 次収束している。縮小率が 0.67 と 1 に近いため、許容誤差 :math:`10^{-12}` に達するまで 69 回もかかっている。:math:`x^2 - 2 = 0` の書き換えの結果を\ :numref:`tab-ch04-rewrite` にまとめる。

.. list-table:: :math:`x^2 - 2 = 0` の書き換えと不動点反復の振る舞い
   :name: tab-ch04-rewrite
   :header-rows: 1
   :widths: 35 20 45

   * - 反復関数 :math:`g(x)`
     - :math:`g'(\sqrt{2})`
     - 振る舞い
   * - :math:`2/x`
     - :math:`-1`
     - 1.5 と 1.333 を交互に繰り返し、収束も発散もしない
   * - :math:`x - (x^2 - 2)/2`
     - :math:`1 - \sqrt{2} \approx -0.414`
     - 振動しながら 1 次収束する（31 回で誤差 :math:`10^{-13}`）
   * - :math:`x + (x^2 - 2)`
     - :math:`1 + 2\sqrt{2} \approx 3.83`
     - 急速に発散する

この表から分かるように、不動点反復の成否は書き換え方で決まる。書き換えを工夫して :math:`g'(x^*)` を 0 にできれば、式 :eq:`eq-ch04-fixed-point-error` の 1 次の項が消えて収束が速くなるはずである。この考えを推し進めたものが次節のニュートン法である。

.. _ch04-newton:

ニュートン法
------------

導出
^^^^

**ニュートン法**\ （Newton's method、ニュートン・ラフソン法とも呼ぶ）は、関数を近似値 :math:`x_k` の周りで 1 次式（接線）で近似し、その 1 次式の零点を次の近似値とする方法である。テイラー展開 :math:`f(x) \approx f(x_k) + f'(x_k)(x - x_k)` の右辺を 0 とおいて :math:`x` について解くと

.. math::
   :label: eq-ch04-newton

   x_{k+1} = x_k - \frac{f(x_k)}{f'(x_k)}

を得る。図形的には、点 :math:`(x_k, f(x_k))` で引いた接線と :math:`x` 軸の交点が :math:`x_{k+1}` になる（:numref:`fig-ch04-newton-steps`）。:math:`f(x) = x^2 - 2` に適用すると :math:`x_{k+1} = (x_k + 2/x_k)/2` となり、これは古代から知られる平方根の計算法（ヘロンの方法）に一致する。

.. figure:: _generated/images/fig_ch04_newton_steps.svg
   :name: fig-ch04-newton-steps
   :width: 80%

   ニュートン法の接線による反復（:math:`f(x) = x^2 - 2`、:math:`x_0 = 3`）

ニュートン法は、反復関数を :math:`g(x) = x - f(x)/f'(x)` とした不動点反復とみなせる。:math:`g'(x) = f(x) f''(x) / f'(x)^2` であり、単根（:math:`f'(x^*) \neq 0`）では :math:`f(x^*) = 0` から :math:`g'(x^*) = 0` となる。前節の最後に述べた「:math:`g'(x^*) = 0` となる書き換え」がまさにニュートン法である。

実装は次のとおりである。導関数 ``df`` を関数として受け取る。停止条件は、修正量 :math:`|x_{k+1} - x_k|` が近似値の大きさに比べて ``tol`` 以下になったこととする。:math:`|x|` が 1 より小さいときは絶対的な基準に切り替えるため ``max(1, |x|)`` を掛けている。

.. literalinclude:: ../examples/ch04_nonlinear_equations/newton.py
   :language: python
   :pyobject: newton
   :linenos:
   :caption: newton.py（ニュートン法）

:download:`newton.py をダウンロード <../examples/ch04_nonlinear_equations/newton.py>`

2 次収束
^^^^^^^^

ニュートン法の収束の速さを導く。:math:`f` が解の近くで 2 回連続微分可能で、:math:`f'(x^*) \neq 0` とする。:math:`x_k` の周りで :math:`f(x^*)` をテイラー展開すると、:math:`x_k` と :math:`x^*` の間のある :math:`\xi_k` について

.. math::

   0 = f(x^*) = f(x_k) + f'(x_k)(x^* - x_k) + \frac{f''(\xi_k)}{2} (x^* - x_k)^2

が成り立つ。両辺を :math:`f'(x_k)` で割り、式 :eq:`eq-ch04-newton` の :math:`x_{k+1} = x_k - f(x_k)/f'(x_k)` を使って整理すると

.. math::
   :label: eq-ch04-newton-error

   e_{k+1} = x_{k+1} - x^* = \frac{f''(\xi_k)}{2 f'(x_k)}\, e_k^2

となる。誤差が前の誤差の 2 乗に比例するので、ニュートン法は **2 次収束**\ する。漸近的な誤差定数は :math:`C = |f''(x^*) / (2 f'(x^*))|` である。2 次収束では、誤差が十分小さくなると 1 回ごとに正しい桁数がおよそ 2 倍になる。ただしこの議論は「:math:`x_k` が解に十分近い」ことを前提とした\ **局所的な収束**\ の結果であり、初期値が遠いと収束しないことがある（:numref:`ch04-failure`）。

:math:`f(x) = x^2 - 2`、:math:`x_0 = 1` での実行結果を示す。

.. literalinclude:: _generated/outputs/newton.txt
   :language: text
   :lines: 1-10

誤差は :math:`8.6 \times 10^{-2}`、:math:`2.5 \times 10^{-3}`、:math:`2.1 \times 10^{-6}`、:math:`1.6 \times 10^{-12}` と、指数がほぼ倍々に減っている。比 :math:`e_k / e_{k-1}^2` は理論値 :math:`|f''(x^*)/(2f'(x^*))| = 1/(2\sqrt{2}) \approx 0.3536` に近づいている。5 回目で誤差が 0（倍精度で最も近い数に一致）になったあと、6 回目では :math:`2.2 \times 10^{-16}` となっている。これは解の近くでは :math:`f(x_k)` の計算に丸め誤差が入り、近似値が :math:`\sqrt{2}` に隣接する浮動小数点数の間で揺れるためであり、これ以上の精度は原理的に得られない（:ref:`2 章 <ch02>`）。停止条件を「修正量が 0 になるまで」とすると、この揺れのせいで止まらないことがあるので、許容誤差には :math:`\eps` より少し大きい値を使う。

重根での収束の低下
^^^^^^^^^^^^^^^^^^

2 次収束の導出では :math:`f'(x^*) \neq 0` を仮定した。:math:`x^*` が :math:`m` 重根（:math:`m \ge 2`）、つまり :math:`f(x) = (x - x^*)^m h(x)`\ （:math:`h(x^*) \neq 0`）の場合を考える。このとき

.. math::

   g(x) = x - \frac{f(x)}{f'(x)} = x - \frac{(x - x^*) h(x)}{m h(x) + (x - x^*) h'(x)}

であり、:math:`x \to x^*` の極限を考えると :math:`g'(x^*) = 1 - 1/m` となる。:math:`m \ge 2` では :math:`g'(x^*) \neq 0` なので、ニュートン法は縮小率 :math:`(m - 1)/m` の **1 次収束に落ちる**。2 重根なら誤差は 1 回ごとに半分、3 重根なら :math:`2/3` 倍にしかならず、二分法と同程度かそれより遅い。:math:`f(x) = (x - 1)^2 (x + 2)` での実行結果の後半は次のとおりで、誤差の比が :math:`1/2` に近づいている。

.. literalinclude:: _generated/outputs/newton.txt
   :language: text
   :lines: 12-

:numref:`fig-ch04-multiple-root` は単根・2 重根・3 重根で誤差の推移を比べたものである。単根では数回で誤差が丸め誤差の水準に達するのに対し、重根では片対数グラフ上で直線（1 次収束）になり、その傾きは :math:`\log_{10}((m-1)/m)` に一致する。2 重根では誤差が :math:`10^{-10}` 程度で頭打ちになっている。これは :numref:`ch04-setting`\ で述べた重根の悪条件のためで、:math:`f` の値の丸め誤差 :math:`\eps` 程度に対して解は :math:`\sqrt{\eps} \approx 10^{-8}` 程度しか決まらず、それより先は修正量が停止条件を満たすかどうかが丸め誤差に左右される。

.. figure:: _generated/images/fig_ch04_multiple_root.svg
   :name: fig-ch04-multiple-root
   :width: 80%

   単根と重根でのニュートン法の誤差の推移（:math:`x_0 = 2`）

重複度 :math:`m` が分かっていれば、修正量を :math:`m` 倍した\ **修正ニュートン法** :math:`x_{k+1} = x_k - m f(x_k)/f'(x_k)` で 2 次収束を取り戻せる（問 4.4）。重複度が分からない場合は、:math:`u(x) = f(x)/f'(x)` が :math:`x^*` を単根にもつことを利用して :math:`u` にニュートン法を適用する方法もあるが、:math:`f''` が必要になる。実務では、重根そのものが悪条件であることを踏まえて、問題の定式化を見直す（例えば :math:`f` を 2 乗した形で解いていないか確認する）ほうがよい場合も多い。

.. _ch04-secant-brent:

割線法とブレント法
------------------

割線法
^^^^^^

ニュートン法は導関数 :math:`f'` を必要とする。:math:`f` が複雑なシミュレーションの結果として与えられる場合など、導関数を式で書けないことは珍しくない。そこで、:math:`f'(x_k)` を直前の 2 点を結ぶ直線（割線）の傾き :math:`(f(x_k) - f(x_{k-1}))/(x_k - x_{k-1})` で置き換えたのが\ **割線法**\ （secant method）である。

.. math::
   :label: eq-ch04-secant

   x_{k+1} = x_k - f(x_k)\, \frac{x_k - x_{k-1}}{f(x_k) - f(x_{k-1})}

初期値は 2 つ必要だが、囲い込み区間である必要はない。1 反復あたりの関数の評価は新しい点での 1 回だけで済む。実装では直前の関数値を保存しておき、同じ点で :math:`f` を 2 回評価しないようにする。

.. literalinclude:: ../examples/ch04_nonlinear_equations/secant.py
   :language: python
   :pyobject: secant
   :linenos:
   :caption: secant.py（割線法）

:download:`secant.py をダウンロード <../examples/ch04_nonlinear_equations/secant.py>`

割線法の誤差は、ニュートン法と同様の解析により解の近くで

.. math::
   :label: eq-ch04-secant-error

   e_{k+1} \approx \frac{f''(x^*)}{2 f'(x^*)}\, e_k\, e_{k-1}

を満たすことが示せる（導出は補間の誤差の式を使う。:ref:`8 章 <ch08>`\ を参照）。:math:`|e_{k+1}| \approx C |e_k|^p` の形を仮定して代入すると、:math:`|e_k|^p \propto |e_k| \cdot |e_k|^{1/p}` から :math:`p = 1 + 1/p`、すなわち :math:`p^2 - p - 1 = 0` を得る。その正の解は黄金比 :math:`p = (1 + \sqrt{5})/2 \approx 1.618` であり、割線法は 2 次には届かないが 1 次より速い\ **超 1 次収束**\ をする。実行結果では、連続する 3 つの誤差から推定した次数が 1.6 前後で揺れながら 1.618 に近い値を示している。

.. literalinclude:: _generated/outputs/secant.txt
   :language: text

収束次数だけを見るとニュートン法（2 次）のほうが速いが、ニュートン法は 1 反復で :math:`f` と :math:`f'` を 1 回ずつ評価する。:math:`f'` の評価の手間が :math:`f` と同程度なら、関数の評価 1 回あたりの収束次数はニュートン法が :math:`\sqrt{2} \approx 1.414`、割線法が 1.618 となり、むしろ割線法が有利である。この「評価 1 回あたりの次数」を\ **効率指数**\ と呼ぶ。

ブレント法
^^^^^^^^^^

割線法やニュートン法は速いが、初期値が悪いと発散することがある。一方、二分法は遅いが必ず収束する。\ **ブレント法**\ （Brent's method）は両者の長所を組み合わせた方法で、SciPy の ``scipy.optimize.brentq`` が実装している、1 変数の方程式の実用上の標準である。本書では実装はせず、考え方だけを説明する。

ブレント法は、常に囲い込み区間 :math:`[a, b]`\ （:math:`f(a)` と :math:`f(b)` が異符号）を保持し、その中で次の点を次の順に試す。

1. **逆 2 次補間**: 直近の 3 点 :math:`(x_i, f(x_i))` を通る 2 次式を、:math:`x` を :math:`y = f(x)` の関数とみなして作り（:math:`x = q(y)`）、:math:`q(0)` を次の点とする。:math:`y` の関数として補間するので、2 次方程式を解く必要がなく、値を代入するだけで済む。3 点のうち 2 点で関数値が一致するなどして使えない場合は割線法の点を使う。
2. **安全確認**: 候補の点が囲い込み区間の中の妥当な範囲にあり、かつ 1 回の修正量が前々回の修正量の半分より小さい（十分な速さで区間が縮んでいる）ことを確かめる。
3. **二分法への切り替え**: 安全確認に失敗した場合は、その回は二分法の中点を使う。

新しい点を計算したら、符号を調べて囲い込み区間を更新する。この仕組みにより、ブレント法は滑らかな関数では解の近くで逆 2 次補間による超 1 次収束（次数は約 1.84）を示し、補間がうまくいかない関数でも二分法の確実さを失わない。Brent は、関数の評価回数が最悪でも二分法の回数の 2 乗程度で抑えられることを示している。:numref:`fig-ch04-brent-flow` にブレント法の 1 反復の判断の流れを示す。

.. graphviz::
   :caption: ブレント法の 1 反復の流れ
   :name: fig-ch04-brent-flow

   digraph brent {
     rankdir=TB;
     node [shape=box, style=rounded, fontsize=11];
     start [label="囲い込み区間 [a, b] と直近の点"];
     iqi [label="逆 2 次補間（または割線法）で\n候補点 s を計算"];
     check [label="s は区間内で、修正量は\n十分に小さいか", shape=diamond];
     use [label="s を採用"];
     bis [label="二分法の中点を採用"];
     update [label="f(s) の符号で\n囲い込み区間を更新"];
     stop [label="区間の幅 < 許容誤差なら終了", shape=box];
     start -> iqi -> check;
     check -> use [label="はい"];
     check -> bis [label="いいえ"];
     use -> update;
     bis -> update;
     update -> stop;
   }

収束の速さの比較
^^^^^^^^^^^^^^^^

ここまでの 4 つの手法を同じ問題 :math:`f(x) = x - \cos x = 0`\ （:math:`x^* \approx 0.7390851332151607`）に適用し、誤差の推移を比べる。二分法は区間 :math:`[0, 1]`、不動点反復は :math:`g(x) = \cos x` で :math:`x_0 = 1`、ニュートン法は :math:`x_0 = 1`、割線法は :math:`x_0 = 0, x_1 = 1` から始める。:numref:`fig-ch04-convergence` は誤差を片対数グラフに描いたものである。

.. figure:: _generated/images/fig_ch04_convergence.svg
   :name: fig-ch04-convergence
   :width: 85%

   各手法の誤差の推移（:math:`f(x) = x - \cos x`）

:ref:`3 章 <ch03>`\ で説明したように、片対数グラフでは 1 次収束が直線になり、その傾きから縮小率が読み取れる。二分法（傾き :math:`\log_{10} 0.5`）と不動点反復（傾き :math:`\log_{10} 0.674`）は直線的に、ニュートン法と割線法は下に曲がりながら急速に減っている。超 1 次収束の次数は片対数グラフからは読み取りにくいので、連続する誤差の組 :math:`(e_k, e_{k+1})` を両対数グラフに描く（:numref:`fig-ch04-order`）。:math:`e_{k+1} \approx C e_k^p` なら :math:`\log e_{k+1} \approx p \log e_k + \log C` なので、点列の傾きが収束次数 :math:`p` になる。

.. figure:: _generated/images/fig_ch04_order.svg
   :name: fig-ch04-order
   :width: 85%

   連続する誤差 :math:`e_k` と :math:`e_{k+1}` の関係（傾きが収束次数）

数値的に次数を推定するには、連続する 3 つの誤差から

.. math::
   :label: eq-ch04-order-estimate

   p_k = \frac{\log(e_{k+1}/e_k)}{\log(e_k/e_{k-1})}

を計算すればよい。比較のサンプルは次のとおりである。

.. literalinclude:: ../examples/ch04_nonlinear_equations/root_convergence.py
   :language: python
   :pyobject: order_estimates
   :linenos:
   :caption: root_convergence.py（収束次数の推定）

:download:`root_convergence.py をダウンロード <../examples/ch04_nonlinear_equations/root_convergence.py>`

.. literalinclude:: _generated/outputs/root_convergence.txt
   :language: text

ニュートン法の推定値は 1.912、1.998 と 2 に近づき、割線法は 1.5〜1.9 の間を揺れながら 1.618 付近の値になっている。1 次収束の 2 つの手法では、反復 5 回目から 35 回目までの平均の縮小率が二分法で 0.5186（理論値 0.5）、不動点反復で 0.6733（理論値 :math:`\sin x^* = 0.6736`）となった。二分法の値が 0.5 からややずれるのは、先に見たように実際の誤差が単調に減らないためである。誤差が :math:`10^{-12}` を下回るまでの反復回数は、二分法 38 回、不動点反復 67 回、ニュートン法 4 回、割線法 6 回であった。

式 :eq:`eq-ch04-order-estimate` の推定式を使うときは、誤差が丸め誤差の水準（:math:`\eps |x^*| \approx 10^{-16}`）に達した後の値を使わないよう注意する。そこでは誤差が理論どおりに減らないので、推定値は意味を持たない。真の解が分からない実際の問題では、:math:`e_k` の代わりに修正量 :math:`|x_{k+1} - x_k|` を使って推定することが多い。超 1 次収束なら :math:`|x_{k+1} - x_k| \approx |e_k|` となるためである。

.. _ch04-failure:

失敗例とニュートン法の吸引領域
------------------------------

ニュートン法が失敗する例
^^^^^^^^^^^^^^^^^^^^^^^^

ニュートン法の 2 次収束は解の近くでの性質であり、初期値が解から遠いと次のような失敗が起こる。

- **振動**: :math:`f(x) = x^3 - 2x + 2` に :math:`x_0 = 0` から適用すると、:math:`x_1 = 1`、:math:`x_2 = 0` となり、0 と 1 を永遠に繰り返す（:numref:`fig-ch04-newton-failure` 左）。
- **発散**: :math:`f(x) = \arctan x` は :math:`x = 0` に唯一の解をもつが、:math:`|x|` が大きいところでグラフがほぼ水平なので、接線と :math:`x` 軸の交点が遠くへ飛ぶ。:math:`|x_0|` が約 1.3917 より大きいと、近似値は符号を変えながら絶対値が増えていく（:numref:`fig-ch04-newton-failure` 右）。:math:`x_0 = 1.3` なら収束する。
- **導関数が 0**: :math:`f'(x_k) = 0` となる点では接線が :math:`x` 軸と交わらず、式 :eq:`eq-ch04-newton` を計算できない。:math:`f'(x_k)` が 0 に近いだけでも :math:`x_{k+1}` は遠くへ飛ぶ。
- **解で微分可能でない**: :math:`f(x) = x^{1/3}` では :math:`x_{k+1} = -2 x_k` となり、どの初期値（:math:`x_0 \ne 0`）からも発散する。2 次収束の仮定（:math:`f''` の存在と :math:`f'(x^*) \neq 0`）が成り立たない例である。

.. figure:: _generated/images/fig_ch04_newton_failure.svg
   :name: fig-ch04-newton-failure
   :width: 95%

   ニュートン法が失敗する例（左: 振動、右: 発散）

これらの例の最初の 6 回の反復を示す。

.. literalinclude:: _generated/outputs/newton_failures.txt
   :language: text

:download:`newton_failures.py をダウンロード <../examples/ch04_nonlinear_equations/newton_failures.py>`

複素平面での吸引領域
^^^^^^^^^^^^^^^^^^^^

ニュートン法は複素数の方程式にもそのまま使える。:math:`f(z) = z^3 - 1` には :math:`1`、:math:`e^{2\pi i/3}`、:math:`e^{-2\pi i/3}` の 3 つの根がある。複素平面の各点を初期値としてニュートン法 :math:`z_{k+1} = z_k - (z_k^3 - 1)/(3 z_k^2)` を行い、どの根に収束したかで色分けしたのが\ :numref:`fig-ch04-basin` である。各根に収束する初期値の集合をその根の\ **吸引領域**\ （basin of attraction）という。色の明るさは収束までの反復回数を表し、暗いほど回数が多い。

.. figure:: _generated/images/fig_ch04_basin.png
   :name: fig-ch04-basin
   :width: 75%

   ニュートン法の吸引領域（:math:`z^3 = 1`、:math:`600 \times 600` の格子）

根の近くには、その根に速く収束する広い領域がある。ところが、3 つの領域の境界は単純な曲線ではなく、境界のどの点の近くにも 3 つすべての吸引領域が入り組んで現れる、フラクタルと呼ばれる複雑な構造をしている。境界の近くから出発すると、初期値のわずかな違いで収束先の根が変わる。原点 :math:`z = 0` では :math:`f'(0) = 0` なので反復できず、原点に写される点もまた反復が破綻する。格子の各点について同時に反復を計算するサンプルは次のとおりである。NumPy の配列演算で全格子点を一度に更新している。

.. literalinclude:: ../examples/ch04_nonlinear_equations/newton_basin.py
   :language: python
   :pyobject: newton_basin
   :linenos:
   :caption: newton_basin.py（吸引領域の計算）

:download:`newton_basin.py をダウンロード <../examples/ch04_nonlinear_equations/newton_basin.py>`

.. literalinclude:: _generated/outputs/newton_basin.txt
   :language: text

:math:`401 \times 401` の格子では、実根 1 に収束する点が約 35%、2 つの複素根にそれぞれ約 32% であった。収束しなかったのは原点の 1 点だけで、実軸上の初期値は原点を除いてすべて実根 1 に収束した（実数の初期値からは実数の近似値しか生まれないため）。

失敗を防ぐ工夫
^^^^^^^^^^^^^^

ニュートン法を実用で使うときは、次のような工夫で大域的な振る舞いを改善する。

1 つ目は\ **囲い込みとの併用**\ である。囲い込み区間を保持しておき、ニュートン法の次の点が区間の外に出たら二分法の中点で置き換える。前節のブレント法と同じ考え方で、導関数が使える場合の安全なニュートン法になる。2 つ目は\ **減速**\ （ダンピング）である。修正量 :math:`s_k = -f(x_k)/f'(x_k)` をそのまま使わず、:math:`|f(x_k + \lambda s_k)| < |f(x_k)|` となるまで :math:`\lambda = 1, 1/2, 1/4, \dots` と縮めてから更新する。多変数の方程式（:numref:`ch04-newton-system`）や最適化（:ref:`15 章 <ch15>`）で広く使われる直線探索の最も簡単な形である。3 つ目は\ **良い初期値**\ を用意することで、グラフを描いて解のおおよその位置を確かめる、二分法で数回絞り込んでからニュートン法に切り替える、物理的に妥当な値から始める、といった方法がある。

.. _ch04-polynomial:

多項式の根
----------

多項式 :math:`p(x) = c_0 x^n + c_1 x^{n-1} + \cdots + c_n` のすべての根（複素根を含む）を求める問題は、行列の固有値問題に置き換えられる。:math:`c_0 = 1` として、次の :math:`n \times n` 行列を考える。

.. math::
   :label: eq-ch04-companion

   C = \begin{pmatrix}
   -c_1 & -c_2 & \cdots & -c_{n-1} & -c_n \\
   1 & 0 & \cdots & 0 & 0 \\
   0 & 1 & \cdots & 0 & 0 \\
   \vdots & & \ddots & & \vdots \\
   0 & 0 & \cdots & 1 & 0
   \end{pmatrix}

この行列の固有多項式 :math:`\det(\lambda I - C)` は :math:`p(\lambda)` に一致する（1 行目に沿って余因子展開するとよい）。したがって :math:`p` の根は :math:`C` の固有値である。この行列を\ **コンパニオン行列**\ （companion matrix）と呼ぶ。固有値は :ref:`7 章 <ch07>`\ で扱う QR 法で、すべてまとめて安定に求められる。NumPy の ``numpy.roots`` もこの方法で多項式の根を計算している。ニュートン法で根を 1 つずつ求めて因数を割り出していく方法（減次）に比べ、初期値を選ぶ必要がなく、重根や複素根も同じように扱える。計算量は :math:`O(n^3)` である。

.. literalinclude:: ../examples/ch04_nonlinear_equations/polynomial_roots.py
   :language: python
   :pyobject: companion
   :linenos:
   :caption: polynomial_roots.py（コンパニオン行列）

:download:`polynomial_roots.py をダウンロード <../examples/ch04_nonlinear_equations/polynomial_roots.py>`

注意すべきは、多項式を係数で表すこと自体が悪条件になりうることである。有名な例が\ **ウィルキンソンの多項式** :math:`w(x) = (x-1)(x-2)\cdots(x-20)` である。根は 1 から 20 の整数ではっきり離れているが、展開した係数は :math:`x^{19}` の係数が :math:`-210`、定数項が :math:`20! \approx 2.4 \times 10^{18}` と桁が大きく異なる。Wilkinson は :math:`x^{19}` の係数を :math:`2^{-23} \approx 1.2 \times 10^{-7}` だけ変えると、根の多くが複素数になることを示した。サンプルの実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/polynomial_roots.txt
   :language: text

係数を相対的に :math:`10^{-9}` 程度変えただけで、10 以上の根が :math:`16.73 \pm 2.81i` のような複素数の組に変わっている。摂動しない係数から ``numpy.roots`` で求めた根でさえ、最大で約 0.09 の誤差がある。係数そのものが倍精度で正確に表せない（:math:`20!` は :math:`2^{53}` を超える）うえに、根が係数のわずかな変化に極めて敏感だからである。これは固有値の計算法の問題ではなく、「係数から根を求める」という問題の悪条件である。根の位置が重要な場面では、多項式を係数ではなく根や他の表現（直交多項式の展開など。:ref:`9 章 <ch09>`）で扱うことを考える。

.. _ch04-newton-system:

多変数のニュートン法
--------------------

:math:`n` 個の未知数 :math:`\bm{x} = (x_1, \dots, x_n)^\top` についての :math:`n` 本の方程式 :math:`\bm{F}(\bm{x}) = \bm{0}` を考える。1 変数のときと同様に、:math:`\bm{x}_k` の周りで 1 次の近似 :math:`\bm{F}(\bm{x}) \approx \bm{F}(\bm{x}_k) + J(\bm{x}_k)(\bm{x} - \bm{x}_k)` をとり、右辺を 0 とおく。ここで :math:`J` は\ **ヤコビ行列**\ （Jacobian matrix）で、その :math:`(i, j)` 成分は :math:`\partial F_i / \partial x_j` である。こうして多変数のニュートン法

.. math::
   :label: eq-ch04-newton-system

   J(\bm{x}_k)\, \bm{s}_k = -\bm{F}(\bm{x}_k), \qquad \bm{x}_{k+1} = \bm{x}_k + \bm{s}_k

を得る。各反復で連立一次方程式を 1 つ解くことになる。式の上では :math:`\bm{x}_{k+1} = \bm{x}_k - J^{-1} \bm{F}` と書けるが、逆行列は計算せずに連立一次方程式として解く（理由は :ref:`5 章 <ch05>`\ で説明する）。解の近くでヤコビ行列が正則で、:math:`\bm{F}` が滑らかなら、1 変数と同じく 2 次収束する。

.. literalinclude:: ../examples/ch04_nonlinear_equations/newton_system.py
   :language: python
   :pyobject: newton_system
   :linenos:
   :caption: newton_system.py（多変数のニュートン法）

:download:`newton_system.py をダウンロード <../examples/ch04_nonlinear_equations/newton_system.py>`

例として、円 :math:`x^2 + y^2 = 4` と双曲線 :math:`xy = 1` の第 1 象限の交点を求める。

.. math::

   \bm{F}(x, y) = \begin{pmatrix} x^2 + y^2 - 4 \\ xy - 1 \end{pmatrix}, \qquad
   J(x, y) = \begin{pmatrix} 2x & 2y \\ y & x \end{pmatrix}

厳密解は :math:`x = \sqrt{2 + \sqrt{3}}`、:math:`y = 1/x` である。初期値 :math:`(2, 0)` からの実行結果は次のとおりで、誤差が :math:`10^{-2}`、:math:`10^{-3}`、:math:`10^{-6}`、:math:`10^{-12}` と 2 次収束している。残差 :math:`\|\bm{F}(\bm{x}_k)\|` も同じ速さで減っている。

.. literalinclude:: _generated/outputs/newton_system.txt
   :language: text

多変数のニュートン法の 1 反復の計算量は、ヤコビ行列の :math:`n^2` 個の成分の計算と、連立一次方程式の求解 :math:`O(n^3)`\ （:ref:`5 章 <ch05>`）である。ヤコビ行列を式で書けない場合は、:math:`j` 列目を差分 :math:`(\bm{F}(\bm{x} + h \bm{e}_j) - \bm{F}(\bm{x}))/h` で近似することが多い（問 4.5。刻み幅 :math:`h` の選び方は :ref:`10 章 <ch10>`\ で扱う）。:math:`n` が大きく毎回ヤコビ行列を作り直すのが高価な場合は、ヤコビ行列を前の反復の情報から少しずつ更新する\ **準ニュートン法**\ （ブロイデン法など）が使われる。収束は超 1 次に落ちるが、1 反復の手間が大幅に減る。最適化での準ニュートン法（BFGS 法）は :ref:`15 章 <ch15>`\ で扱う。

多変数の場合、二分法のような「必ず収束する」方法は無い。そのため、初期値の選び方や減速の工夫は 1 変数のとき以上に重要になる。境界値問題を差分法で離散化して得られる非線形方程式（:ref:`13 章 <ch13>`）や、陰解法の各ステップで解く方程式（:ref:`12 章 <ch12>`）では、物理的に妥当な初期値や前の時刻の解を初期値にすることで、ニュートン法がよく収束する。

.. _ch04-scipy:

SciPy による求解
----------------

実務では、自作の実装ではなく SciPy の ``scipy.optimize`` の関数を使う。1 変数の方程式には ``brentq`` と ``root_scalar``、多変数の方程式には ``root`` がある。

.. literalinclude:: ../examples/ch04_nonlinear_equations/scipy_rootfinding.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: scipy_rootfinding.py（SciPy による求解）

:download:`scipy_rootfinding.py をダウンロード <../examples/ch04_nonlinear_equations/scipy_rootfinding.py>`

.. literalinclude:: _generated/outputs/scipy_rootfinding.txt
   :language: text

``brentq(f, a, b)`` は囲い込み区間 :math:`[a, b]` を与えてブレント法で解く。:math:`f(a)` と :math:`f(b)` が同符号だとエラーになる。``full_output=True`` を指定すると、反復回数などの情報を含む ``RootResults`` も返す。許容誤差は ``xtol``\ （絶対）と ``rtol``\ （相対）で指定し、既定の ``rtol`` は計算機イプシロンの 4 倍程度に設定されている。この例では、ブレント法は 7 回の反復（関数の評価 8 回）で二分法（47 回）と同じ精度に達している。

``root_scalar`` は 1 変数の解法を統一した窓口で、``method`` に ``"brentq"``、``"bisect"``、``"newton"``、``"secant"`` などを指定する。``bracket`` を与えると囲い込み型の手法が、``x0`` と ``fprime`` を与えるとニュートン法が使われる。結果の ``converged`` 属性で収束したかどうかを必ず確かめる。``root`` は多変数の方程式の解法で、既定の ``method="hybr"`` は MINPACK のパウエルのハイブリッド法（ニュートン法の方向と最急降下の方向を組み合わせ、修正量の大きさを制限する方法）である。ヤコビ行列を ``jac`` で与えなければ差分で近似される。

手法の選び方を\ :numref:`tab-ch04-choice` にまとめる。

.. list-table:: 非線形方程式の解法の選び方
   :name: tab-ch04-choice
   :header-rows: 1
   :widths: 30 30 40

   * - 状況
     - 推奨
     - 理由
   * - 1 変数で、符号の変わる区間が分かる
     - ``brentq``
     - 必ず収束し、通常は超 1 次収束で速い
   * - 1 変数で、良い初期値と導関数がある
     - ``root_scalar(method="newton")``
     - 2 次収束。ただし失敗に備えて ``converged`` を確認する
   * - 1 変数で、導関数が無く区間も分からない
     - ``root_scalar(method="secant")``
     - 導関数が不要。失敗したら区間を探してから ``brentq``
   * - 多項式のすべての根
     - ``numpy.roots``
     - コンパニオン行列の固有値として一度に求める
   * - 多変数の方程式
     - ``root``\ （必要なら ``jac`` を与える）
     - ニュートン法系の手法で、大域的な収束の工夫がある

まとめ
------

- 非線形方程式は反復法で解く。解の存在は中間値の定理で確かめ、解の条件数 :math:`1/|f'(x^*)|` が大きい（特に重根）と、どの方法でも解は精度よく決まらない。
- 二分法は囲い込み区間があれば必ず収束し、必要な反復回数が事前に分かるが、1 次収束（縮小率 1/2）で遅い。
- 不動点反復 :math:`x_{k+1} = g(x_k)` は :math:`|g'(x^*)| < 1` なら縮小率 :math:`|g'(x^*)|` で 1 次収束する。同じ方程式でも書き換え方で収束・発散が変わる。
- ニュートン法は単根で 2 次収束するが、局所的な収束であり、初期値によっては振動・発散する。重根では 1 次収束に落ちる。:math:`z^3 = 1` の吸引領域の境界はフラクタルになる。
- 割線法は導関数を使わずに次数 1.618 で収束する。ブレント法は囲い込みと逆 2 次補間・割線法を組み合わせ、確実さと速さを両立する。
- 収束次数は連続する誤差から :math:`p_k = \log(e_{k+1}/e_k)/\log(e_k/e_{k-1})` で推定でき、:math:`(e_k, e_{k+1})` の両対数グラフの傾きとしても読み取れる。
- 多項式の根はコンパニオン行列の固有値として求められるが、係数から根を求める問題は悪条件になりやすい。
- 多変数のニュートン法は各反復でヤコビ行列を係数とする連立一次方程式を解く。実務では ``brentq``・``root_scalar``・``root`` を使う。

確認問題
--------

.. _ex-ch04-1:

**問 4.1**\ （計算・導出）正の数 :math:`a` について、:math:`f(x) = x^2 - a` にニュートン法を適用した反復式を導け。また、誤差 :math:`e_k = x_k - \sqrt{a}` について :math:`e_{k+1} = e_k^2 / (2 x_k)` が成り立つことを示し、:math:`x_0 > 0` ならば :math:`k \ge 1` で :math:`x_k \ge \sqrt{a}` となること（したがって収束が単調になること）を説明せよ。:ref:`→ 解答 <ans-ch04-1>`

.. _ex-ch04-2:

**問 4.2**\ （計算・導出）区間 :math:`[0, 4]` で二分法を行い、解の誤差を :math:`10^{-8}` 以下に保証したい。中点を何回計算すればよいか。また、倍精度の浮動小数点数で区間 :math:`[1, 2]` から二分法を続けると、およそ何回で区間がそれ以上縮まなくなるか。:ref:`→ 解答 <ans-ch04-2>`

.. _ex-ch04-3:

**問 4.3**\ （考察）方程式 :math:`x^3 - x - 1 = 0`\ （実数解は約 1.3247）を解くため、:math:`g_1(x) = x^3 - 1` と :math:`g_2(x) = (x + 1)^{1/3}` の 2 通りの不動点反復を考える。それぞれが解の近くから出発して収束するかどうかを :math:`g'(x^*)` から判定し、収束する場合は 1 回あたりおよそ何倍に誤差が縮むかを答えよ。:ref:`→ 解答 <ans-ch04-3>`

.. _ex-ch04-4:

**問 4.4**\ （実装）\ :math:`f(x) = (x - 1)^2 (x + 2)` に、通常のニュートン法と修正ニュートン法 :math:`x_{k+1} = x_k - 2 f(x_k)/f'(x_k)` を :math:`x_0 = 2` から適用し、誤差の比 :math:`e_k/e_{k-1}` と :math:`e_k/e_{k-1}^2` を比べよ。修正ニュートン法が 2 次収束することを確かめ、漸近的な誤差定数を理論値と比べよ。:ref:`→ 解答 <ans-ch04-4>`

.. _ex-ch04-5:

**問 4.5**\ （実装）連立方程式 :math:`x^2 + y^2 = 4`、:math:`e^x + y = 1` を、初期値 :math:`(1, -1.5)` から多変数のニュートン法で解け。ヤコビ行列を解析的に与えた場合と、前進差分（刻み幅 :math:`h = \sqrt{\eps}\max(1, |x_j|)`）で近似した場合とで誤差の推移を比べ、差分近似が収束の速さにどう影響するかを考察せよ。:ref:`→ 解答 <ans-ch04-5>`

.. _ex-ch04-6:

**問 4.6**\ （考察）ある装置の設計で、パラメータ :math:`x` を変えて 1 回数分かかるシミュレーションを実行し、その出力 :math:`f(x)` が 0 になる :math:`x` を求めたい。:math:`f` の導関数は得られないが、:math:`f(0) < 0`、:math:`f(10) > 0` であることは分かっている。二分法・ニュートン法（導関数を差分で近似）・割線法・ブレント法のどれを使うべきか、関数の評価回数と確実さの観点から論じよ。:ref:`→ 解答 <ans-ch04-6>`
