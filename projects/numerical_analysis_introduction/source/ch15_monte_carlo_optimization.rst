.. _ch15:

モンテカルロ法と最適化
======================

この章では、乱数を使って数値を求めるモンテカルロ法と、関数の最小値を探す最適化の基本的な手法を扱う。2 つは一見無関係に見えるが、どちらも「方程式を直接解くのではなく、試行をくり返して答えに近づく」計算であり、誤差と計算量の見積もり方に共通点が多い。前半では、疑似乱数の性質と再現性の確保、一様乱数から任意の分布の乱数を作る方法、モンテカルロ積分の誤差が :math:`O(1/\sqrt{N})` で減ることとその信頼区間、誤差を小さくする分散減少法と準モンテカルロ法、ランダムウォークと拡散の関係を説明する。後半では、最適化問題の定式化から始めて、1 次元の黄金分割探索、勾配降下法と直線探索、ニュートン法と準ニュートン法（BFGS 法）を実装し、ローゼンブロック関数での振る舞いを比べる。最後に ``scipy.optimize.minimize`` の手法の選び方をまとめる。

.. _ch15-rng:

疑似乱数
--------

計算機が作る乱数は、決まった漸化式で生成される\ **疑似乱数**\ （pseudo-random number）である。内部状態 :math:`s_k` を :math:`s_{k+1} = T(s_k)` で更新し、状態から出力 :math:`u_k = G(s_k)` を取り出す。同じ初期状態（**シード**、seed）から始めれば同じ数列が得られるので、真の乱数ではない。それでも、統計的な検定で真の一様乱数と区別できないほど性質がよければ、モンテカルロ法の計算には十分である。むしろ、同じシードで同じ結果が再現できることは、プログラムの検証やデバッグに欠かせない性質である。

よく使われる生成器に、メルセンヌ・ツイスタ（Mersenne Twister、MT19937）と PCG64 がある。メルセンヌ・ツイスタは周期 :math:`2^{19937} - 1` をもち、長く標準として使われてきた。PCG64 は 128 ビットの線形合同法の状態に置換（permutation）を組み合わせた生成器で、状態が小さく高速であり、統計的な検定の成績もよい。NumPy の現在の推奨 API である ``numpy.random.Generator`` は、既定で PCG64 を使う。古い ``numpy.random.seed`` と ``numpy.random.rand`` などの関数は、プログラム全体で 1 つの状態を共有するため、どこで乱数が消費されたかによって結果が変わりやすい。新しく書くプログラムでは ``rng = np.random.default_rng(シード)`` で生成器を作り、それを関数に引数で渡すのがよい。

並列計算で複数の乱数列が必要なときは、シードを 0、1、2、… と手で変えるのではなく、``numpy.random.SeedSequence`` の ``spawn`` で子のシードを作る。``SeedSequence`` は与えた整数を十分に攪拌して初期状態を作るので、近いシードどうしでも相関の無い乱数列が得られる。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_rng_streams.py
   :language: python
   :pyobject: make_streams
   :linenos:
   :caption: mc_rng_streams.py（独立な乱数列を作る）

:download:`mc_rng_streams.py をダウンロード <../examples/ch15_monte_carlo_optimization/mc_rng_streams.py>`

実行結果は次のとおりである。同じシードからは同じ乱数が得られ、ビット生成器を MT19937 に変えると別の数列になる。``spawn`` で作った 4 本の列の標本平均は、いずれも 0.5 から標準誤差（:math:`1/\sqrt{12 \times 10^6} \approx 2.89 \times 10^{-4}`）の数倍以内に収まっている。

.. literalinclude:: _generated/outputs/mc_rng_streams.txt
   :language: text

再現性について注意を 2 つ加える。第一に、同じシードでも NumPy の版が変わると分布の変換の実装が変わり、結果が変わることがある（一様乱数そのものは保たれることが多いが、保証されているわけではない）。結果を記録するときは、シードとともにライブラリの版も記録する。第二に、乱数の品質は暗号用途の安全性とは別の概念である。パスワードや鍵の生成には Python の ``secrets`` モジュールを使い、モンテカルロ法用の生成器を使ってはならない。

.. _ch15-sampling:

乱数の生成法
------------

生成器が直接作るのは区間 :math:`[0, 1)` の一様乱数である。指数分布や正規分布など、ほかの分布に従う乱数はこれを変換して作る。NumPy の ``Generator`` には主な分布のメソッド（``exponential``・``normal`` など）が揃っているので実務ではそれを使えばよいが、ここでは変換の基本である逆関数法と棄却法を説明する。

逆関数法
^^^^^^^^

累積分布関数 :math:`F(x) = P(X \le x)` が連続で狭義単調増加なら、:math:`U` を :math:`[0, 1)` の一様乱数として :math:`X = F^{-1}(U)` は分布 :math:`F` に従う。実際、

.. math::
   :label: eq-ch15-inverse

   P(F^{-1}(U) \le x) = P(U \le F(x)) = F(x)

となる。これを\ **逆関数法**\ （inverse transform method）という。例えば率 :math:`\lambda` の指数分布では :math:`F(x) = 1 - e^{-\lambda x}` なので :math:`X = -\log(1 - U) / \lambda` である。:math:`U` が 0 に近いとき :math:`\log(1 - U)` は桁落ちするので、``numpy.log1p`` を使う（:ref:`2 章 <ch02>`\ の ``expm1`` と同じ考え方である）。逆関数法は :math:`F^{-1}` が簡単な式で書けるときに有効で、乱数 1 個につき一様乱数 1 個しか使わない。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_sampling.py
   :language: python
   :pyobject: inverse_transform_exponential
   :linenos:
   :caption: mc_sampling.py（逆関数法）

棄却法
^^^^^^

:math:`F^{-1}` が式で書けない場合は\ **棄却法**\ （rejection sampling）を使う。区間 :math:`[a, b]` 上の密度 :math:`f(x)` が :math:`f(x) \le M` を満たすとき、:math:`x` を :math:`[a, b]` の一様乱数、:math:`y` を :math:`[0, M]` の一様乱数として作り、:math:`y \le f(x)` のときだけ :math:`x` を採用する。点 :math:`(x, y)` は長方形 :math:`[a, b] \times [0, M]` に一様に散らばり、採用されるのは曲線 :math:`y = f(x)` の下の点だけなので、採用された :math:`x` の密度は :math:`f` に比例する。採用される確率（採択率）は曲線の下の面積と長方形の面積の比 :math:`1 / (M(b - a))` である。上界 :math:`M` が密度の最大値より大きすぎると、採択率が下がって無駄な乱数が増える。提案分布を一様分布ではなく :math:`f` に形の近い分布 :math:`g` にし、:math:`f(x) \le c\, g(x)` を満たす :math:`c` を使えば、採択率は :math:`1/c` になる。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_sampling.py
   :language: python
   :pyobject: rejection_sampling
   :linenos:
   :caption: mc_sampling.py（棄却法）

:download:`mc_sampling.py をダウンロード <../examples/ch15_monte_carlo_optimization/mc_sampling.py>`

ループで 1 点ずつ判定すると遅いので、提案をまとめて作って配列の比較で一度に判定している。ベータ分布 Beta(2, 5) の密度 :math:`30x(1-x)^4` で試した結果を次に示す。

.. literalinclude:: _generated/outputs/mc_sampling.txt
   :language: text

標本平均・標本分散は理論値とよく一致し、採択率も :math:`1/M` に一致している。:numref:`fig-ch15-sampling` は 2 つの方法の様子である。右図の青い点（採択）の横座標の分布が、目標の密度になる。

.. figure:: _generated/images/fig_ch15_sampling.png
   :name: fig-ch15-sampling
   :width: 100%

   逆関数法で作った指数分布の乱数（左）と、棄却法の採択・棄却の様子（右）

.. _ch15-mc-integration:

モンテカルロ積分と誤差
----------------------

区間 :math:`[a, b]` での積分 :math:`I = \int_a^b f(x)\,dx` は、:math:`X` を :math:`[a, b]` の一様乱数とすれば :math:`I = (b - a) E[f(X)]` と期待値で書ける。そこで独立な標本 :math:`X_1, \dots, X_N` の平均で期待値を置き換えたものが\ **モンテカルロ積分**\ （Monte Carlo integration）である。

.. math::
   :label: eq-ch15-mc

   \hat{I}_N = \frac{b - a}{N} \sum_{i=1}^{N} f(X_i)

:math:`Y_i = (b - a) f(X_i)` の分散を :math:`\sigma^2` とすると、独立な確率変数の和の分散は分散の和なので

.. math::
   :label: eq-ch15-mc-var

   \operatorname{Var}(\hat{I}_N) = \frac{\sigma^2}{N}, \qquad \sqrt{E[(\hat{I}_N - I)^2]} = \frac{\sigma}{\sqrt{N}}

となる。誤差は :math:`O(N^{-1/2})` で減り、この次数は\ **積分の次元によらない**。:ref:`11 章 <ch11>`\ で見たように、:math:`d` 次元の積分に 1 次元の公式を各方向に使う方法は、:math:`p` 次の公式でも点数 :math:`N` に対して誤差が :math:`O(N^{-p/d})` でしか減らない（次元の呪い）。:math:`d` が大きくなると :math:`p/d < 1/2` となり、モンテカルロ法の方が有利になる。逆に 1 次元や 2 次元の滑らかな関数では、ガウス求積などの方がはるかに速く収束する。精度を 1 桁上げるには標本を 100 倍にしなければならないことも覚えておく。

モンテカルロ法のもう 1 つの利点は、誤差を\ **同じ標本から推定できる**\ ことである。:math:`\sigma` を標本標準偏差 :math:`s` で置き換えた :math:`s/\sqrt{N}` を標準誤差という。中心極限定理により :math:`N` が大きければ :math:`\hat{I}_N` はほぼ正規分布に従うので、

.. math::
   :label: eq-ch15-ci

   \hat{I}_N \pm 1.96 \frac{s}{\sqrt{N}}

が真値を含む確率は約 95 % になる。これを 95 % **信頼区間**\ （confidence interval）という。決定論的な数値積分では誤差の評価に別の計算が要るのに対し、モンテカルロ法では推定値と誤差の目安が同時に得られる。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_integration.py
   :language: python
   :pyobject: mc_integrate
   :linenos:
   :caption: mc_integration.py（モンテカルロ積分）

:download:`mc_integration.py をダウンロード <../examples/ch15_monte_carlo_optimization/mc_integration.py>`

:math:`\int_0^1 e^x\,dx = e - 1` で試した結果を示す。:math:`f(X) = e^X` の分散は :math:`(e^2 - 1)/2 - (e - 1)^2 \approx 0.242` なので、:math:`\sigma \approx 0.492` である。

.. literalinclude:: _generated/outputs/mc_integration.txt
   :language: text

200 回の試行から求めた RMS 誤差は理論値 :math:`\sigma/\sqrt{N}` とよく一致し、両対数での傾きは :math:`-0.492` と :math:`-1/2` に近い。:math:`N = 1000` の信頼区間が真値を含んだ割合は 0.954 で、95 % という設計どおりである。:math:`N = 100` の行のように、信頼区間が真値を含まないことも約 20 回に 1 回は起こる（:numref:`fig-ch15-mc-error` の右図の赤い区間）。これは計算の誤りではなく、信頼区間の定義どおりの振る舞いである。

.. figure:: _generated/images/fig_ch15_mc_error.svg
   :name: fig-ch15-mc-error
   :width: 100%

   モンテカルロ積分の RMS 誤差と標本数（左）、30 回の試行の 95 % 信頼区間（右）

信頼区間 :eq:`eq-ch15-ci` は正規分布による近似なので、標本数が少ないときや、まれな事象の確率を推定するとき（:math:`Y_i` のほとんどが 0 のとき）には被覆率が 95 % を下回る。また :math:`\sigma^2` が無限大になる被積分関数（例えば :math:`x^{-0.6}` を :math:`[0, 1]` で積分する場合）では、推定値は収束しても誤差が :math:`N^{-1/2}` で減らず、標準誤差の推定も当てにならない。

.. _ch15-variance-reduction:

分散減少法
----------

誤差 :eq:`eq-ch15-mc-var` を小さくするには :math:`N` を増やすか :math:`\sigma` を減らすしかない。:math:`N` を 100 倍にして 1 桁を得るより、推定量を工夫して分散を減らす方が効率がよいことが多い。このような工夫を\ **分散減少法**\ （variance reduction）という。ここでは代表的な 2 つを説明する。

重点サンプリング
^^^^^^^^^^^^^^^^

期待値 :math:`I = E_p[h(X)] = \int h(x) p(x)\,dx` を、別の密度 :math:`q(x)` からの標本で

.. math::
   :label: eq-ch15-importance

   I = \int h(x) \frac{p(x)}{q(x)} q(x)\,dx = E_q\!\left[h(X) w(X)\right], \qquad w(x) = \frac{p(x)}{q(x)}

と書き直して推定するのが\ **重点サンプリング**\ （importance sampling）である。:math:`w` を重み（尤度比）という。:math:`q` を :math:`|h(x)| p(x)` に比例する形に近づけるほど分散は小さくなり、:math:`h \ge 0` で :math:`q = hp/I` とできれば分散は 0 になる（ただし :math:`I` を知っている必要があるので、これは目標の形を示すだけである）。逆に、:math:`p` が大きいところで :math:`q` が小さすぎると重みが大きくなり、分散がかえって増えるので注意が要る。

重点サンプリングが特に効くのは、まれな事象の確率である。標準正規分布で :math:`P(Z > 4) \approx 3.17 \times 10^{-5}` を素朴に推定すると、:math:`10^5` 個の標本でも :math:`Z > 4` となるのは平均 3 個程度で、相対誤差は 50 % を超える。平均を 4 にずらした正規分布 :math:`N(4, 1)` から標本を作れば、約半数が :math:`Z > 4` の領域に入る。重みは :math:`w(x) = \varphi(x)/\varphi(x - 4) = e^{-4x + 8}` である（:math:`\varphi` は標準正規分布の密度）。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_variance_reduction.py
   :language: python
   :pyobject: tail_importance
   :linenos:
   :caption: mc_variance_reduction.py（重点サンプリング）

制御変量
^^^^^^^^

推定したい :math:`E[Y]` に対し、:math:`Y` と相関が強く、期待値 :math:`\mu_C` が分かっている確率変数 :math:`C` があれば、

.. math::
   :label: eq-ch15-control

   Z = Y - b\,(C - \mu_C)

も :math:`E[Z] = E[Y]` を満たす。分散は :math:`\operatorname{Var}(Z) = \operatorname{Var}(Y) - 2b \operatorname{Cov}(Y, C) + b^2 \operatorname{Var}(C)` で、これを最小にする :math:`b^* = \operatorname{Cov}(Y, C)/\operatorname{Var}(C)` を使うと

.. math::
   :label: eq-ch15-control-var

   \operatorname{Var}(Z) = (1 - \rho^2) \operatorname{Var}(Y)

となる（:math:`\rho` は :math:`Y` と :math:`C` の相関係数）。この :math:`C` を\ **制御変量**\ （control variate）という。:math:`E[e^U]`\ （:math:`U` は :math:`[0, 1)` の一様乱数）に制御変量 :math:`C = U`\ （:math:`\mu_C = 1/2`）を使うと、:math:`\rho \approx 0.992` なので分散は約 60 分の 1 になる。:math:`b^*` は標本から推定するのが普通で、そのために生じる偏りは :math:`O(1/N)` であり、通常は無視できる。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_variance_reduction.py
   :language: python
   :pyobject: exp_control_variate
   :linenos:
   :caption: mc_variance_reduction.py（制御変量）

:download:`mc_variance_reduction.py をダウンロード <../examples/ch15_monte_carlo_optimization/mc_variance_reduction.py>`

実行結果を示す。重点サンプリングでは標準誤差が約 50 分の 1 になり、制御変量では分散の比が約 61 になった。

.. literalinclude:: _generated/outputs/mc_variance_reduction.txt
   :language: text

:numref:`fig-ch15-variance-reduction` は、標本数に対する相対 RMS 誤差である。どちらの方法も傾き :math:`-1/2` は変わらず、直線が下に平行移動している。分散減少法は収束の次数を上げるのではなく、定数 :math:`\sigma` を小さくする方法である。素朴な方法で同じ精度を得るには、分散の比の分だけ多くの標本が必要になる。

.. figure:: _generated/images/fig_ch15_variance_reduction.svg
   :name: fig-ch15-variance-reduction
   :width: 100%

   分散減少法の効果。重点サンプリング（左）と制御変量（右）

.. _ch15-qmc:

準モンテカルロ法
----------------

乱数の点は偶然に偏り、ところどころに隙間や塊ができる（:numref:`fig-ch15-qmc-points` の左）。点を最初から均等に散らばるように決定論的に作れば、誤差はもっと速く減るはずである。このような点列を\ **低食い違い列**\ （low-discrepancy sequence）といい、これを使う積分を\ **準モンテカルロ法**\ （quasi-Monte Carlo method）という。代表的なものにハルトン列（Halton sequence、各次元で異なる素数を基数とする基数逆順列）とソボル列（Sobol sequence、2 進数の演算で作る列）がある。

点の偏りの尺度を食い違い量（discrepancy）\ :math:`D_N^*` という。原点を頂点とする任意の箱について「箱に入る点の割合」と「箱の体積」の差の最大値である。コクスマ・フラウカの不等式（Koksma-Hlawka inequality）によれば、積分の誤差は

.. math::
   :label: eq-ch15-koksma

   \left| \frac{1}{N} \sum_{i=1}^{N} f(\bm{x}_i) - \int_{[0,1]^d} f(\bm{x})\,d\bm{x} \right| \le V(f)\, D_N^*

で抑えられる（:math:`V(f)` は関数の変動の大きさを表す量）。低食い違い列では :math:`D_N^* = O((\log N)^d / N)` なので、:math:`N` が十分大きければ誤差はほぼ :math:`O(1/N)` で減り、モンテカルロ法の :math:`O(1/\sqrt{N})` より速い。ただし :math:`(\log N)^d` の因子のため、高次元で :math:`N` が小さいときには利点が見えにくい。また、決定論的な点列では誤差の推定ができない。そこで、点列に乱数による変換（スクランブル）をかけた\ **ランダム化準モンテカルロ法**\ がよく使われる。スクランブルした点列は各点が一様分布に従いながら均等さを保つので、独立な数回の試行のばらつきから信頼区間を作れる。

SciPy では ``scipy.stats.qmc`` に ``Sobol``・``Halton`` などがある。ソボル列は点数を 2 のべき乗にしたときに均等性の性質が保証されるので、``random_base2(m)`` で :math:`2^m` 点を作るのがよい（``random(n)`` で 2 のべき乗でない点数を求めると警告が出る）。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_quasi.py
   :language: python
   :pyobject: points
   :linenos:
   :caption: mc_quasi.py（点列の生成）

:download:`mc_quasi.py をダウンロード <../examples/ch15_monte_carlo_optimization/mc_quasi.py>`

.. figure:: _generated/images/fig_ch15_qmc_points.png
   :name: fig-ch15-qmc-points
   :width: 100%

   単位正方形に置いた 256 点。一様乱数（左）には隙間と塊があり、ソボル列（中）とハルトン列（右）はより均等である

5 次元の積分 :math:`\int_{[0,1]^5} \prod_{i=1}^{5} (\pi/2) \sin(\pi x_i)\,d\bm{x} = 1` で、3 種類の点列の誤差を比べた結果を示す。スクランブルの乱数を変えて 20 回試行し、RMS 誤差を求めた。

.. literalinclude:: _generated/outputs/mc_quasi.txt
   :language: text

モンテカルロ法の傾きは :math:`-0.52` で理論どおり、ソボル列は :math:`-0.98`、ハルトン列は :math:`-0.86` であった（:numref:`fig-ch15-qmc-error`）。:math:`N = 65536` ではソボル列の誤差がモンテカルロ法の約 100 分の 1 になっている。準モンテカルロ法の効果は被積分関数の滑らかさと「実質的な次元」に依存し、不連続な関数や、すべての変数が強く絡み合った高次元の関数では効果が小さくなる。

.. figure:: _generated/images/fig_ch15_qmc_error.svg
   :name: fig-ch15-qmc-error
   :width: 80%

   5 次元の積分でのモンテカルロ法と準モンテカルロ法の RMS 誤差

.. _ch15-random-walk:

ランダムウォークと拡散
----------------------

モンテカルロ法は積分だけでなく、確率的な現象そのもののシミュレーションにも使う。最も基本的な例が\ **ランダムウォーク**\ （random walk）である。:math:`d` 次元の粒子が時間 :math:`\Delta t` ごとに、各座標に平均 0、分散 :math:`\sigma^2` の独立な変位 :math:`\bm{\xi}_k` を受けるとする。:math:`n` ステップ後の位置は :math:`\bm{x}_n = \sum_{k=1}^{n} \bm{\xi}_k` で、変位どうしが独立なので交差項の期待値が 0 になり、

.. math::
   :label: eq-ch15-msd

   E\left[|\bm{x}_n|^2\right] = \sum_{k=1}^{n} E\left[|\bm{\xi}_k|^2\right] = n d \sigma^2 = 2 d D t, \qquad D = \frac{\sigma^2}{2 \Delta t}, \quad t = n \Delta t

となる。平均二乗変位（mean square displacement、MSD）が時間に比例することが拡散の特徴であり、比例係数から\ **拡散係数** :math:`D` が決まる。さらに中心極限定理により、各座標の分布は分散 :math:`2Dt` の正規分布に近づく。これは拡散方程式 :math:`u_t = D \Delta u` の基本解（:ref:`14 章 <ch14>`\ で扱った熱方程式の解）と同じ形である。つまり、多数の粒子のランダムウォークは熱方程式の確率的な解法になっている。逆に、熱方程式の差分法の陽解法（FTCS）は、格子上のランダムウォークの確率の時間発展と見ることもできる。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/mc_random_walk.py
   :language: python
   :pyobject: random_walk
   :linenos:
   :caption: mc_random_walk.py（ランダムウォーク）

:download:`mc_random_walk.py をダウンロード <../examples/ch15_monte_carlo_optimization/mc_random_walk.py>`

``cumsum`` で変位を累積すれば、ループを書かずに全粒子の軌跡が作れる。実行結果と\ :numref:`fig-ch15-random-walk` から、平均二乗変位が :math:`4Dt` に沿って増えることが分かる。4000 個の粒子の平均なので、理論値との比は 1 から数 % ずれる。

.. literalinclude:: _generated/outputs/mc_random_walk.txt
   :language: text

.. figure:: _generated/images/fig_ch15_random_walk.svg
   :name: fig-ch15-random-walk
   :width: 100%

   2 次元のランダムウォークの軌跡（左）と平均二乗変位（右）

ランダムウォークによる解法は、粒子数 :math:`N` に対して統計誤差が :math:`O(1/\sqrt{N})` でしか減らないので、低次元の拡散方程式を高い精度で解く目的では差分法に劣る。一方、複雑な形状の領域、高次元の問題、ある 1 点だけの値が欲しい場合（その点から出発する粒子だけを追えばよい）などでは有力な方法になる。

.. _ch15-optimization:

最適化問題の定式化
------------------

ここから後半の最適化に移る。**最適化**\ （optimization）とは、目的関数 :math:`f: \mathbb{R}^n \to \mathbb{R}` を最小にする :math:`\bm{x}` を探す問題である。最大化は :math:`-f` の最小化に直せるので、最小化だけを考える。:math:`\bm{x}` に条件が無ければ制約なし最適化、:math:`g_i(\bm{x}) \le 0` や :math:`h_j(\bm{x}) = 0` などの条件があれば制約付き最適化という。:ref:`9 章 <ch09>`\ の最小二乗法は、目的関数が残差の二乗和である最適化問題の特別な場合である。

:math:`f` が滑らかなら、:math:`\bm{x}^*` が局所的な最小点であるための必要条件は勾配が 0 になること :math:`\nabla f(\bm{x}^*) = \bm{0}` であり、さらにヘッセ行列 :math:`\nabla^2 f(\bm{x}^*)` が正定値なら :math:`\bm{x}^*` は（狭義の）局所最小点である。これはテイラー展開

.. math::
   :label: eq-ch15-taylor

   f(\bm{x}^* + \bm{p}) = f(\bm{x}^*) + \nabla f(\bm{x}^*)^{\mathsf T} \bm{p} + \frac{1}{2} \bm{p}^{\mathsf T} \nabla^2 f(\bm{x}^*) \bm{p} + O(\|\bm{p}\|^3)

から分かる。ここで重要なのは、この条件で分かるのは\ **局所解**\ （local minimum）だけだという点である。定義域全体で最小の\ **大域解**\ （global minimum）を見つけることは一般には非常に難しい。:math:`f` が凸関数なら局所解は大域解になるが、そうでなければ、初期値を変えて何度も解く、大域的最適化の手法（後述）を使う、などの工夫が要る。

本節以降で手法の比較に使うのは\ **ローゼンブロック関数**\ （Rosenbrock function）

.. math::
   :label: eq-ch15-rosenbrock

   f(x, y) = (1 - x)^2 + 100 (y - x^2)^2

である。最小点は :math:`(1, 1)`、最小値は 0 である。最小点は放物線 :math:`y = x^2` に沿った細長く曲がった谷の底にあり、谷の方向にはほとんど傾きが無いのに、谷を横切る方向には急である。最小点でのヘッセ行列の条件数は約 2500 で、悪条件な最適化問題の典型例として使われる。初期値は慣例に従い :math:`(-1.2, 1)` とする。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/opt_rosenbrock.py
   :language: python
   :pyobject: rosenbrock_grad
   :linenos:
   :caption: opt_rosenbrock.py（ローゼンブロック関数の勾配）

:download:`opt_rosenbrock.py をダウンロード <../examples/ch15_monte_carlo_optimization/opt_rosenbrock.py>`

勾配やヘッセ行列の式を手で導くときは誤りが入りやすい。:ref:`10 章 <ch10>`\ の差分近似や複素ステップ微分と比べて確かめておくとよい（``scipy.optimize.check_grad`` も使える）。

.. _ch15-golden:

1 次元の最適化（黄金分割探索）
------------------------------

まず 1 変数の関数 :math:`f(x)` を区間 :math:`[a, b]` で最小化する。:math:`f` が区間内でただ 1 つの極小をもつ（単峰である）と仮定する。区間内の 2 点 :math:`c < d` で関数値を比べ、:math:`f(c) < f(d)` なら最小点は :math:`[a, d]` に、そうでなければ :math:`[c, b]` にある。これは :ref:`4 章 <ch04>`\ の二分法に似ているが、根の探索と違って 1 点の値だけでは区間を絞れず、2 点の比較が必要である。

毎回 2 点を新しく評価すると効率が悪いので、残った区間の内部の点を次の反復でも使い回したい。区間の長さを 1 として :math:`c = 1 - \tau`、:math:`d = \tau`\ （:math:`1/2 < \tau < 1`）とし、:math:`[0, \tau]` が残ったとする。新しい区間での右側の点 :math:`\tau \cdot \tau` が古い :math:`c = 1 - \tau` に一致すれば、評価は 1 回で済む。この条件

.. math::
   :label: eq-ch15-golden

   \tau^2 = 1 - \tau \quad \Longrightarrow \quad \tau = \frac{\sqrt{5} - 1}{2} \approx 0.618

の解は黄金比 :math:`\varphi = (1 + \sqrt{5})/2` の逆数である。このため、この方法を\ **黄金分割探索**\ （golden-section search）という。区間の長さは関数の評価 1 回ごとに 0.618 倍になり、収束は 1 次収束である（:ref:`3 章 <ch03>`）。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/opt_golden_section.py
   :language: python
   :pyobject: golden_section
   :linenos:
   :caption: opt_golden_section.py（黄金分割探索）

:download:`opt_golden_section.py をダウンロード <../examples/ch15_monte_carlo_optimization/opt_golden_section.py>`

:math:`f(x) = e^x - 2x`\ （最小点 :math:`\log 2`）で試した結果を示す。

.. literalinclude:: _generated/outputs/opt_golden_section.txt
   :language: text

区間の長さの比はちょうど 0.618 である。注目したいのは、許容誤差を ``1e-15`` にしても最小点の誤差が :math:`7 \times 10^{-9}` 程度より小さくならないことである。最小点の近くでは :math:`f(x^* + \delta) \approx f(x^*) + f''(x^*) \delta^2 / 2` と変化が :math:`\delta` の 2 乗でしか現れず、これが関数値の丸め誤差 :math:`\eps |f(x^*)|` より小さいと、2 点の大小を正しく判定できない。したがって最小点の位置は相対的に :math:`\sqrt{\eps} \approx 1.5 \times 10^{-8}` 程度の精度でしか決まらない。根を求める問題（:math:`\eps` 程度まで決まる）との大きな違いであり、最適化の停止条件を厳しくしすぎても無駄である。SciPy の ``minimize_scalar`` の既定の手法（ブレント法、Brent's method）は、黄金分割探索に放物線補間を組み合わせて速く収束させたもので、関数の評価 14 回で同程度の精度に達している。

.. _ch15-gradient:

勾配降下法と直線探索
--------------------

多変数の関数では、反復 :math:`\bm{x}_{k+1} = \bm{x}_k + \alpha_k \bm{p}_k` で最小点に近づく。:math:`\bm{p}_k` を探索方向、:math:`\alpha_k > 0` を歩幅（ステップ長）という。:math:`\nabla f(\bm{x}_k)^{\mathsf T} \bm{p}_k < 0` なら、十分小さい :math:`\alpha` で :math:`f` は必ず減る。このような :math:`\bm{p}_k` を降下方向という。最も単純な選び方は、:math:`f` が最も急に減る方向 :math:`\bm{p}_k = -\nabla f(\bm{x}_k)` で、これを\ **勾配降下法**\ （gradient descent、最急降下法）という。

歩幅の決め方が重要である。固定の :math:`\alpha` では、大きすぎると発散し、小さすぎると進まない。:math:`\alpha` を毎回 1 次元の最小化で厳密に決める（厳密な直線探索）のは費用がかかりすぎる。実用的なのは、「十分に減った」と言える条件を満たす :math:`\alpha` で妥協する方法である。**アルミホ条件**\ （Armijo condition）

.. math::
   :label: eq-ch15-armijo

   f(\bm{x}_k + \alpha \bm{p}_k) \le f(\bm{x}_k) + c_1 \alpha \nabla f(\bm{x}_k)^{\mathsf T} \bm{p}_k \qquad (0 < c_1 < 1)

は、実際の減少量が 1 次近似で予測される減少量の :math:`c_1` 倍以上あることを要求する（:math:`c_1 = 10^{-4}` がよく使われる）。:math:`\alpha = 1` などから始めて、条件を満たすまで :math:`\alpha` を :math:`\rho` 倍（例えば半分）にする方法を\ **バックトラッキング直線探索**\ （backtracking line search）という。降下方向なら十分小さい :math:`\alpha` で必ず条件が満たされるので、探索は有限回で終わる。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/opt_gradient_descent.py
   :language: python
   :pyobject: backtracking
   :linenos:
   :caption: opt_gradient_descent.py（バックトラッキング直線探索）

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/opt_gradient_descent.py
   :language: python
   :pyobject: gradient_descent
   :linenos:
   :caption: opt_gradient_descent.py（勾配降下法）

:download:`opt_gradient_descent.py をダウンロード <../examples/ch15_monte_carlo_optimization/opt_gradient_descent.py>`

ローゼンブロック関数での結果を示す。

.. literalinclude:: _generated/outputs/opt_gradient_descent.txt
   :language: text

勾配のノルムが :math:`10^{-6}` 以下になるまでに 15110 回の反復を要した。:numref:`fig-ch15-opt-paths` の左図を見ると、勾配降下法は谷の底を細かくジグザグに進んでいる。勾配は等高線に垂直なので、細長い谷では谷を横切る方向を向き、谷に沿った方向にはほとんど進めない。2 次関数 :math:`f = \frac{1}{2}\bm{x}^{\mathsf T} A \bm{x}` で厳密な直線探索を使う場合、:ref:`6 章 <ch06>`\ の最急降下法と同じ解析により、誤差（:math:`A` で測ったノルム）は 1 反復ごとに最悪で :math:`(\kappa - 1)/(\kappa + 1)` 倍にしか減らない（:math:`\kappa` はヘッセ行列の条件数）。条件数が大きいと 1 に近くなり、反復回数は :math:`\kappa` に比例して増える。

.. _ch15-newton-bfgs:

ニュートン法と準ニュートン法
----------------------------

ニュートン法
^^^^^^^^^^^^

勾配降下法が 1 次の情報（勾配）しか使わないのに対し、**ニュートン法**\ （Newton's method）は 2 次の情報（ヘッセ行列）も使う。:math:`\bm{x}_k` のまわりの 2 次近似

.. math::
   :label: eq-ch15-quad-model

   m_k(\bm{p}) = f(\bm{x}_k) + \bm{g}_k^{\mathsf T} \bm{p} + \frac{1}{2} \bm{p}^{\mathsf T} H_k \bm{p}, \qquad \bm{g}_k = \nabla f(\bm{x}_k), \quad H_k = \nabla^2 f(\bm{x}_k)

を最小にする :math:`\bm{p}` は、:math:`\nabla m_k = \bm{0}` から

.. math::
   :label: eq-ch15-newton

   H_k \bm{p}_k = -\bm{g}_k

を解いて得られる。これは :ref:`4 章 <ch04>`\ の多変数のニュートン法を方程式 :math:`\nabla f(\bm{x}) = \bm{0}` に適用したものと同じであり、最小点の近くでは 2 次収束する。ヘッセ行列は等高線の曲がり具合を表すので、細長い谷でも谷の方向を正しく向いた探索方向が得られる。

ただし注意点がある。第一に、:math:`H_k` が正定値でないと :math:`\bm{p}_k` は降下方向とは限らず、極大点や鞍点に向かうことがある。第二に、初期値が遠いと 2 次近似が当てにならない。実装では、直線探索と組み合わせ、:math:`\bm{p}_k` が降下方向でなければ勾配の方向に切り替えるなどの安全策をとる（より本格的には、:math:`H_k` に :math:`\mu I` を足して正定値にする方法や、信頼領域法を使う）。第三に、:math:`n` 変数ではヘッセ行列の計算に :math:`O(n^2)` 個の 2 階偏導関数、連立方程式の求解に :math:`O(n^3)` の計算量が要る。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/opt_newton_bfgs.py
   :language: python
   :pyobject: newton_minimize
   :linenos:
   :caption: opt_newton_bfgs.py（直線探索付きのニュートン法）

BFGS 法
^^^^^^^

ヘッセ行列を計算せず、反復の途中で得られる勾配の変化から近似を組み立てるのが\ **準ニュートン法**\ （quasi-Newton method）である。:math:`\bm{s}_k = \bm{x}_{k+1} - \bm{x}_k`、:math:`\bm{y}_k = \bm{g}_{k+1} - \bm{g}_k` とすると、テイラー展開から :math:`\bm{y}_k \approx H \bm{s}_k` が成り立つ。そこで、ヘッセ行列の逆行列の近似 :math:`B_{k+1}` に\ **セカント条件** :math:`B_{k+1} \bm{y}_k = \bm{s}_k` を課し、これを満たす範囲で :math:`B_k` からの変化が最も小さくなるように更新する。この考え方から導かれる最も成功した更新式が **BFGS 法**\ （Broyden-Fletcher-Goldfarb-Shanno method）である。

.. math::
   :label: eq-ch15-bfgs

   B_{k+1} = \left(I - \rho_k \bm{s}_k \bm{y}_k^{\mathsf T}\right) B_k \left(I - \rho_k \bm{y}_k \bm{s}_k^{\mathsf T}\right) + \rho_k \bm{s}_k \bm{s}_k^{\mathsf T}, \qquad \rho_k = \frac{1}{\bm{y}_k^{\mathsf T} \bm{s}_k}

探索方向は :math:`\bm{p}_k = -B_k \bm{g}_k` で、連立方程式を解く必要が無く、1 反復の計算量は :math:`O(n^2)` である。:math:`B_k` が正定値で\ **曲率条件** :math:`\bm{y}_k^{\mathsf T} \bm{s}_k > 0` が成り立てば、:math:`B_{k+1}` も正定値に保たれ、:math:`\bm{p}_k` は常に降下方向になる。曲率条件を保証するために、実用的な実装ではアルミホ条件に加えて勾配の減少を要求するウルフ条件（Wolfe conditions）を満たす直線探索を使う。ここでの簡単な実装ではアルミホ条件だけを使い、曲率条件が満たされないときは更新を飛ばしている。収束は最小点の近くで超 1 次収束になる。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/opt_newton_bfgs.py
   :language: python
   :pyobject: bfgs
   :linenos:
   :caption: opt_newton_bfgs.py（BFGS 法）

:download:`opt_newton_bfgs.py をダウンロード <../examples/ch15_monte_carlo_optimization/opt_newton_bfgs.py>`

実行結果を示す。

.. literalinclude:: _generated/outputs/opt_newton_bfgs.txt
   :language: text

ニュートン法は 22 回、BFGS 法は 39 回の反復で収束した。最後の数反復の誤差を見ると、ニュートン法は :math:`10^{-3} \to 10^{-6} \to 10^{-10}` と桁数がほぼ倍になる 2 次収束、BFGS 法はそれより遅いが 1 次収束より明らかに速い超 1 次収束である。:numref:`fig-ch15-opt-paths` の軌跡と\ :numref:`fig-ch15-opt-convergence` の誤差の推移から、2 次の情報を（近似的にでも）使うことで、谷に沿って大きな歩幅で進めることが分かる。

.. figure:: _generated/images/fig_ch15_opt_paths.svg
   :name: fig-ch15-opt-paths
   :width: 100%

   ローゼンブロック関数の等高線と各手法の軌跡（■ が初期値、★ が最小点）

.. figure:: _generated/images/fig_ch15_opt_convergence.svg
   :name: fig-ch15-opt-convergence
   :width: 80%

   最小点との距離の推移（横軸は対数）

大規模な問題では、:math:`n \times n` の行列 :math:`B_k` を保持するのも負担になる。**L-BFGS 法**\ （limited-memory BFGS）は、最近の :math:`m` 組（5〜20 程度）の :math:`(\bm{s}_k, \bm{y}_k)` だけを保持し、:math:`B_k \bm{g}_k` を :math:`O(mn)` の計算で求める。変数が数万〜数百万ある問題でも使えるので、大規模な滑らかな最適化の標準的な手法になっている。

.. _ch15-scipy:

SciPy による最適化
------------------

実務では ``scipy.optimize.minimize`` を使う。手法は ``method`` で指定し、勾配 ``jac`` やヘッセ行列 ``hess`` を関数で与えられるなら与える（与えなければ差分近似で計算され、関数の評価回数が増え、精度も落ちる）。主な手法を\ :numref:`tab-ch15-minimize` にまとめる。

.. list-table:: scipy.optimize.minimize の主な手法
   :name: tab-ch15-minimize
   :header-rows: 1
   :widths: 18 22 60

   * - 手法
     - 必要な情報
     - 特徴と使いどころ
   * - ``Nelder-Mead``
     - 関数値のみ
     - 単体（シンプレックス）を変形させる直接探索法。微分できない関数や雑音のある関数に使えるが、収束が遅く、次元が高いと失敗しやすい。
   * - ``Powell``
     - 関数値のみ
     - 座標方向などの 1 次元探索をくり返す。勾配が無いときの選択肢。
   * - ``CG``
     - 勾配
     - 非線形の共役勾配法。メモリが少なくて済む。
   * - ``BFGS``
     - 勾配
     - 中規模（数百変数程度まで）の滑らかな問題の標準。勾配を省略すると差分近似を使う。
   * - ``L-BFGS-B``
     - 勾配
     - 記憶量を抑えた BFGS 法に、変数の上下限（箱型の制約）を加えたもの。大規模な問題に向く。
   * - ``Newton-CG``・``trust-exact`` など
     - 勾配とヘッセ行列
     - ヘッセ行列（またはその積）を使うニュートン型の手法。2 階微分が安く求まるときに有効。
   * - ``SLSQP``
     - 勾配（制約の勾配も）
     - 逐次二次計画法。等式・不等式制約付きの中小規模の問題に使う。
   * - ``trust-constr``
     - 勾配（ヘッセ行列があればよい）
     - 信頼領域法による制約付き最適化。大規模・疎な制約にも対応する。

次のサンプルは、2 次元と 20 次元のローゼンブロック関数（``scipy.optimize.rosen``。20 次元では隣り合う変数の組の和になっている）で手法を比べたものと、制約付きの例である。

.. literalinclude:: ../examples/ch15_monte_carlo_optimization/opt_scipy_minimize.py
   :language: python
   :pyobject: constrained_example
   :linenos:
   :caption: opt_scipy_minimize.py（制約付きの最小化）

:download:`opt_scipy_minimize.py をダウンロード <../examples/ch15_monte_carlo_optimization/opt_scipy_minimize.py>`

.. literalinclude:: _generated/outputs/opt_scipy_minimize.txt
   :language: text

2 次元では全手法が収束しているが、関数の評価回数には大きな差がある。20 次元になると Nelder-Mead 法は 20000 回の評価でも収束せず、Powell 法は収束したものの 2 万回近い評価を要した。勾配を使う手法は数百回以内で収束しており、なかでも BFGS 法の評価回数が最も少ない。この結果から得られる指針は次のとおりである。勾配が計算できるなら必ず与え、中規模なら ``BFGS``、大規模なら ``L-BFGS-B`` を最初に試す。勾配が無く関数が滑らかでない場合に限って ``Nelder-Mead`` や ``Powell`` を使う。結果の ``success`` と ``message`` は必ず確認し、収束しなかった場合を見逃さないようにする。

制約付きの例では、単位円板 :math:`x^2 + y^2 \le 1` の中でローゼンブロック関数を最小化した。最小点 :math:`(0.7864, 0.6177)` は円周上にあり、制約が効いている（有効制約）。このとき最小点では目的関数の勾配と制約の勾配が平行になる（カルーシュ・キューン・タッカー条件、KKT 条件）。``SLSQP`` は ``{"type": "ineq", "fun": g}``\ （:math:`g(\bm{x}) \ge 0` を表す）という辞書形式の制約も受け付けるが、ここでは ``trust-constr`` と共通に使える ``NonlinearConstraint`` を使った。変数の上下限だけなら ``Bounds`` を ``L-BFGS-B`` に与えればよい。

最後に、ここまでの手法はすべて\ **局所的**\ な最適化であり、初期値の近くの局所解を見つけるだけであることを強調しておく。多数の局所解をもつ関数では、多数の初期値から局所最適化を行う方法（マルチスタート）や、``scipy.optimize`` の ``basinhopping``・``differential_evolution``・``dual_annealing`` などの大域的最適化の手法を使う。これらは乱数を使って探索範囲を広げる方法で、前半のモンテカルロ法の考え方と結び付いている。ただし大域解が得られる保証は無く、計算量も大きい。

まとめ
------

- 疑似乱数は決定論的な数列であり、シードを固定すれば結果を再現できる。NumPy では ``default_rng`` で ``Generator``\ （既定は PCG64）を作って関数に渡し、並列計算の独立な乱数列は ``SeedSequence.spawn`` で作る。
- 一様乱数から任意の分布の乱数を作るには、累積分布関数の逆関数が使えれば逆関数法、使えなければ棄却法を使う。棄却法の採択率は上界の取り方で決まる。
- モンテカルロ積分の誤差は :math:`\sigma/\sqrt{N}` で、次元によらない。標本から標準誤差と信頼区間が同時に求まるのが大きな利点である。精度を 1 桁上げるには標本数が 100 倍必要になる。
- 分散減少法（重点サンプリング・制御変量）は誤差の次数を変えずに定数 :math:`\sigma` を小さくする。まれな事象の確率には重点サンプリングが特に有効である。
- 準モンテカルロ法は低食い違い列を使い、滑らかな関数ではほぼ :math:`O(1/N)` の誤差を実現する。ソボル列の点数は 2 のべき乗にし、誤差の推定にはスクランブルによるランダム化を使う。
- ランダムウォークの平均二乗変位は時間に比例し、粒子の分布は拡散方程式の解に従う。
- 最適化の手法は局所解を探す。黄金分割探索は 1 次元の単峰関数で確実に 1 次収束し、最小点の位置は :math:`\sqrt{\eps}` 程度の精度でしか決まらない。
- 勾配降下法は単純だが、悪条件の問題では反復回数が条件数に比例して増える。ニュートン法は 2 次収束するがヘッセ行列とその正定値性が必要で、BFGS 法は勾配の変化から逆ヘッセ行列を近似して超 1 次収束を実現する。
- 実務では ``scipy.optimize.minimize`` を使い、勾配を与えて ``BFGS`` または ``L-BFGS-B`` から試す。制約付きなら ``SLSQP`` か ``trust-constr`` を使う。

確認問題
--------

.. _ex-ch15-1:

**問 15.1**\ （計算・導出）(a) 区間 :math:`[0, 1]` 上の密度 :math:`f(x) = 2x` に従う乱数を逆関数法で作る式を導け。(b) 区間 :math:`[a, b]` 上の密度 :math:`f` に対し、一様分布を提案とし上界 :math:`M` を使う棄却法の採択率が :math:`1/(M(b - a))` であることを示せ。:ref:`→ 解答 <ans-ch15-1>`

.. _ex-ch15-2:

**問 15.2**\ （実装）単位正方形に一様乱数の点を :math:`N` 個置き、四分円 :math:`x^2 + y^2 \le 1` に入る割合から :math:`\pi` を推定するプログラムを書け。推定値 :math:`\pm 1.96 \times` 標準誤差の区間が :math:`\pi` を含む割合（被覆率）を、:math:`N = 10, 30, 100, 1000, 10000` について 2000 回の試行で調べ、結果を説明せよ。:ref:`→ 解答 <ans-ch15-2>`

.. _ex-ch15-3:

**問 15.3**\ （考察）10 次元の単位超立方体での積分を、各方向に 10 点のガウス・ルジャンドル公式を使う直積型の公式で求める場合と、モンテカルロ法で求める場合を、必要な関数の評価回数と誤差の観点から比べよ。また、準モンテカルロ法で求めた値の誤差を評価するにはどうすればよいか。:ref:`→ 解答 <ans-ch15-3>`

.. _ex-ch15-4:

**問 15.4**\ （計算・導出）黄金分割探索で、長さ 2 の初期区間を長さ :math:`10^{-8}` 以下に縮めるには、関数を何回評価する必要があるか。また、最小点の位置を :math:`\sqrt{\eps}` 程度より正確に求められない理由を、テイラー展開を使って説明せよ。:ref:`→ 解答 <ans-ch15-4>`

.. _ex-ch15-5:

**問 15.5**\ （実装）2 次関数 :math:`f(x, y) = (x^2 + \kappa y^2)/2` を、厳密な直線探索を使う勾配降下法と BFGS 法で最小化し、勾配のノルムが :math:`10^{-8}` 以下になるまでの反復回数を :math:`\kappa = 1, 10, 100, 1000, 10000` について比べよ。初期値は :math:`(1, 1/\kappa)` とする。:ref:`→ 解答 <ans-ch15-5>`

.. _ex-ch15-6:

**問 15.6**\ （考察）関数 :math:`f(x, y) = x^2 - y^2 + y^4/4` に、直線探索を使わない純粋なニュートン法 :math:`\bm{x}_{k+1} = \bm{x}_k - H_k^{-1} \bm{g}_k` を初期値 :math:`(1, 0.1)` から適用すると何が起こるか。ヘッセ行列の正定値性に注目して説明し、対策を述べよ。:ref:`→ 解答 <ans-ch15-6>`
