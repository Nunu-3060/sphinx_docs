.. _ch16:

シミュレーションの実践とまとめ
==============================

最後の章では、これまでの章で学んだ手法を組み合わせて、実際にシミュレーションを行うときの作法をまとめる。前半では、方程式を扱いやすい形に直す無次元化、プログラムが正しく方程式を解いているかを確かめる検証（製造解の方法）、収束試験と保存量の確認、計算時間の見積もりと改善を説明する。後半では 2 つの総合演習を行う。1 つめは常微分方程式の例として振り子と惑星軌道（ケプラー問題）を取り上げ、積分法による保存量の振る舞いの違いを調べる。2 つめは偏微分方程式の例として 2 次元の熱伝導を取り上げ、陽解法と陰解法の安定性・計算量・収束を比べる。最後に、本書全体の手法の選び方をフローチャートにまとめ、さらに学ぶための道しるべを示す。個々の手法の導出は前の章に任せ、ここではそれらを\ **どう使い、どう確かめるか**\ に重点を置く。

.. _ch16-nondim:

無次元化とスケーリング
----------------------

物理の方程式をそのまま数値計算すると、多くの物理定数を持ち回ることになり、変数の大きさも問題ごとに大きく異なる。そこで、代表的な長さ・時間・温度などの尺度で変数を割って、単位を持たない量（無次元量）に直すのが普通である。これを\ **無次元化**\ （nondimensionalization）という。

振り子の例で説明する。長さ :math:`L` の糸につるした質点の振れ角 :math:`\theta(t)` は

.. math::
   :label: eq-ch16-pendulum-dim

   \frac{d^2 \theta}{dt^2} = -\frac{g}{L} \sin\theta

に従う。時間の尺度を :math:`t_0 = \sqrt{L/g}` として :math:`\tau = t/t_0` とおくと、:math:`d^2\theta/dt^2 = (g/L)\, d^2\theta/d\tau^2` なので

.. math::
   :label: eq-ch16-pendulum

   \frac{d^2 \theta}{d\tau^2} = -\sin\theta

となり、パラメータが 1 つも無くなる。つまり、どんな長さの振り子も、時間の尺度を変えれば同じ方程式に従う。数値計算は式 :eq:`eq-ch16-pendulum` を 1 回だけ行えばよく、結果は :math:`t = t_0 \tau` で元の単位に戻せる。

同じように、ケプラー問題 :math:`\ddot{\bm{r}} = -GM \bm{r} / |\bm{r}|^3` では、長さを軌道長半径 :math:`a`、時間を :math:`\sqrt{a^3/GM}` で測ると :math:`GM = 1`、:math:`a = 1` の方程式になり、周期は :math:`2\pi` になる。熱伝導方程式 :math:`\partial_t T = \alpha \Delta T`\ （:math:`\alpha` は熱拡散率）では、長さを板の大きさ :math:`L`、時間を :math:`L^2/\alpha`、温度を基準の温度差 :math:`T_1 - T_0` で測り :math:`u = (T - T_0)/(T_1 - T_0)` とすると、:math:`\partial_t u = \Delta u` となる。時間の尺度 :math:`L^2/\alpha` は「熱が距離 :math:`L` を伝わるのにかかる時間」の目安であり、例えば :math:`L = 0.1` m の鋼板（:math:`\alpha \approx 1.2 \times 10^{-5}` :math:`\mathrm{m^2/s}`）なら約 830 秒である。

無次元化の利点は次の 3 つである。第一に、本質的なパラメータの数が減り、どのパラメータの組み合わせ（無次元数）が解の振る舞いを決めるかが分かる。例えば減衰振動では、質量・減衰係数・ばね定数の 3 つではなく、減衰比 1 つが振る舞いを決める（:ref:`問 16.1 <ex-ch16-1>`）。第二に、変数の大きさが 1 の程度にそろうので、:ref:`2 章 <ch02>`\ で見た桁あふれや情報落ち、許容誤差の設定の難しさ（``solve_ivp`` の ``atol`` は変数の大きさに合わせる必要がある）を避けやすい。第三に、時間刻みや格子幅をどの程度にすべきかの見当が付く。陽解法の安定条件 :math:`\Delta t \le h^2/4`\ （後述）も、無次元の形で覚えておけば、元の単位では :math:`\Delta t \le h^2/(4\alpha)` とすぐに分かる。

無次元化に近い考え方として、変数の\ **スケーリング**\ がある。連立一次方程式や最適化で、変数の大きさが極端に異なる（例えば長さを m と μm で混ぜる）と、行列やヘッセ行列の条件数が人工的に大きくなる（:ref:`5 章 <ch05>`、:ref:`15 章 <ch15>`）。変数を典型的な大きさで割っておくことは、手法を選ぶ前にできる最も安価な改善である。

.. _ch16-vv:

検証と妥当性確認
----------------

シミュレーションの結果を信頼するには、2 種類の確認が必要である。**検証**\ （verification）は「方程式を正しく解いているか」、すなわちプログラムが意図した数学モデルを、見積もった精度で解いているかの確認である。**妥当性確認**\ （validation）は「正しい方程式を解いているか」、すなわち数学モデルが現実の現象を目的に足る精度で表しているかの確認で、実験や観測との比較によって行う。2 つを合わせて V&V という。順序が重要で、検証が済んでいないプログラムの結果を実験と比べても、食い違いがモデルの誤りなのかプログラムの誤りなのか区別できない。本書の範囲は主に検証である。

検証はさらに、プログラムに誤りが無いことを確かめる\ **コードの検証**\ と、個々の計算結果の離散化誤差を見積もる\ **解の検証**\ に分けられる。コードの検証で最も確実なのは、厳密解が分かっている問題で解き、格子を細かくしたときの誤差が理論どおりの次数で減ることを確かめる方法である。単に「誤差が小さい」ことではなく「次数が理論と一致する」ことを確かめるのが要点である。誤差が小さいだけなら偶然の可能性があるが、次数の一致は離散化のすべての項が正しく実装されていることの強い証拠になる。

製造解の方法
^^^^^^^^^^^^

問題は、実際に解きたい方程式（変数係数、非線形、複雑な境界条件）では厳密解が分からないことである。そこで逆向きに考える。まず解 :math:`u_m(x)` を\ **好きに決め**、それを方程式に代入して右辺（湧き出し項）や境界条件を計算し、その右辺を与えて解く。数値解が :math:`u_m` に正しい次数で収束すれば、プログラムは検証される。これを\ **製造解の方法**\ （method of manufactured solutions、MMS）という。製造解は物理的に意味がある必要は無く、すべての項が 0 でなくなるような滑らかな関数を選ぶ（例えば多項式や :math:`\sin` だけだと、特定の項が偶然消えて誤りを見逃すことがある）。

例として、変数係数の拡散方程式

.. math::
   :label: eq-ch16-mms-problem

   -\frac{d}{dx}\left( k(x) \frac{du}{dx} \right) = f(x) \quad (0 < x < 1), \qquad u(0) = u(1) = 0, \qquad k(x) = 1 + x^2

を考える。製造解を :math:`u_m = e^x \sin(\pi x)` とすると、右辺は :math:`f = -k' u_m' - k u_m''` である。差分化には、係数を半整数点 :math:`x_{i \pm 1/2}` で評価する保存形の差分

.. math::
   :label: eq-ch16-conservative

   -\frac{k_{i+1/2} (u_{i+1} - u_i) - k_{i-1/2} (u_i - u_{i-1})}{h^2} = f_i

を使う（:ref:`13 章 <ch13>`\ の差分法と同じく三重対角行列になる）。比較のため、:math:`-(k u')' = -k u'' - k' u'` の :math:`k' u'` の項を落として :math:`-k_i (u_{i+1} - 2u_i + u_{i-1})/h^2 = f_i` とした「誤りを含む実装」も用意した。

.. literalinclude:: ../examples/ch16_practice/vv_manufactured.py
   :language: python
   :pyobject: solve_conservative
   :linenos:
   :caption: vv_manufactured.py（保存形の差分）

:download:`vv_manufactured.py をダウンロード <../examples/ch16_practice/vv_manufactured.py>`

.. literalinclude:: _generated/outputs/vv_manufactured.txt
   :language: text

正しい実装は誤差がきれいに 2 次で減る。誤りを含む実装は、誤差が約 0.1 で止まり、格子を細かくしても減らない（:numref:`fig-ch16-mms`）。ここで注意したいのは、誤りを含む実装の解も、グラフに描けば「それらしい」形をしていることである。誤差 10 % の解は目で見ても誤りに気付きにくく、物理的な直観に頼った確認では見逃される。収束試験はこうした誤りを機械的に検出できる。

.. figure:: _generated/images/fig_ch16_mms.svg
   :name: fig-ch16-mms
   :width: 80%

   製造解の方法による収束試験。正しい実装は傾き 2 で収束し、誤りを含む実装は収束しない

.. _ch16-convergence:

収束試験と保存量の確認
----------------------

収束試験
^^^^^^^^

格子幅（または時間刻み）を :math:`h, h/2, h/4, \dots` と変えて誤差 :math:`e_h` を求め、

.. math::
   :label: eq-ch16-observed-order

   p_{\mathrm{obs}} = \frac{\log(e_h / e_{h/2})}{\log 2}

で観測された次数を求める。これを理論の次数と比べるのが\ **収束試験**\ （convergence test）である。両対数グラフの傾きを読むのと同じことである（:ref:`3 章 <ch03>`）。

厳密解が無い実際の計算でも、3 つの格子の解 :math:`u_h, u_{h/2}, u_{h/4}` があれば、誤差が :math:`C h^p` の形をしていると仮定して

.. math::
   :label: eq-ch16-three-grid

   p_{\mathrm{obs}} \approx \frac{1}{\log 2} \log \frac{\| u_h - u_{h/2} \|}{\| u_{h/2} - u_{h/4} \|}, \qquad u - u_{h/4} \approx \frac{u_{h/4} - u_{h/2}}{2^{p} - 1}

と、次数と最も細かい格子の解の誤差を見積もれる。後者は :ref:`10 章 <ch10>`\ のリチャードソン補外と同じ考え方である（解の検証）。比べるのは同じ点（粗い格子の点）での値か、積分量・最大値など格子によらない量にする。

収束試験で注意すべきことが 3 つある。第一に、誤差の式 :math:`C h^p` は :math:`h` が十分小さい\ **漸近領域**\ でしか成り立たない。粗い格子で次数を測ると理論とずれる。後で見るように、ケプラー問題のオイラー法は 1 周期に数千ステップを使っても漸近領域に入らない。第二に、:math:`h` が小さすぎると丸め誤差が支配的になり、誤差が減らなくなる（:ref:`10 章 <ch10>`\ の刻み幅と誤差の V 字型）。第三に、時間と空間の両方を離散化する場合、両方の誤差が混ざる。:math:`O(\Delta t + h^2)` の手法で :math:`\Delta t \propto h` として細かくすると、観測される次数は 1 になる。どちらの誤差を見ているのかを意識して、片方を十分小さくするか、:math:`\Delta t \propto h^2` のように比率を決めて細かくする。

保存量の確認
^^^^^^^^^^^^

多くの物理系には保存量がある。力学系のエネルギー・運動量・角運動量、熱伝導（断熱境界）の全熱量、流体の質量などである。数値解で保存量がどれだけ保たれているかは、厳密解が無くても計算できる便利な診断である。保存量が大きくずれていれば、刻み幅が粗すぎるか、手法が問題に合っていないか、プログラムに誤りがある。

ただし、保存量が保たれていることは\ **必要条件であって十分条件ではない**。後で見るように、Verlet 法はエネルギーの誤差が長時間にわたって有界に保たれ、角運動量は丸め誤差の範囲で保存されるが、軌道の位相（惑星がいまどこにいるか）は時間とともにずれていく。保存量の確認は収束試験の代わりにはならず、両方を行う必要がある。

.. _ch16-performance:

性能
----

正しく動くことを確かめたら、次は必要な精度の計算が現実的な時間で終わるかを考える。性能を考える順序は、(1) 計算量の見積もり、(2) 測定による遅い部分の特定、(3) 改善、である。測定せずに推測で最適化してはならない。

計算量の見積もり
^^^^^^^^^^^^^^^^

2 次元の熱伝導方程式を、各方向 :math:`n` 点（未知数 :math:`N = n^2`、格子幅 :math:`h \approx 1/n`）の格子で時刻 :math:`T` まで解く場合を見積もる。陽解法（FTCS）は 1 ステップが :math:`O(N)` だが、安定条件 :math:`\Delta t \le h^2/4` のためステップ数が :math:`O(T/h^2) = O(n^2)` となり、全体で :math:`O(n^4)` になる。格子を 2 倍細かくすると計算時間は 16 倍になる。陰解法（クランク・ニコルソン法）なら精度だけで :math:`\Delta t \propto h` と選べるのでステップ数は :math:`O(n)` で済む。1 ステップには疎行列の連立方程式の求解が必要になるが、LU 分解を最初に 1 回だけ行えば、各ステップは前進・後退代入だけになり、2 次元の 5 点差分では分解の結果（フィルインを含む）の非零要素数がおおよそ :math:`O(N \log N)` に抑えられる（入れ替えの順序を適切に選んだ場合）。したがって全体で :math:`O(n^3 \log n)` 程度となり、細かい格子ほど陰解法が有利になる。このように、安定条件による時間刻みの制限は計算量に直結する。

ベクトル化
^^^^^^^^^^

Python では、配列の要素を 1 つずつ処理するループは遅い。1 回の演算ごとに型の判定やオブジェクトの生成が行われるからである。NumPy の配列演算（スライスを使った演算）や疎行列とベクトルの積は、同じ計算をコンパイルされたコードでまとめて行う。これを\ **ベクトル化**\ （vectorization）という。次のサンプルは、5 点差分のラプラシアンを二重ループ・スライス・疎行列の 3 通りで計算し、``timeit`` で時間を比べたものである。

.. literalinclude:: ../examples/ch16_practice/perf_vectorize.py
   :language: python
   :pyobject: laplace_slice
   :linenos:
   :caption: perf_vectorize.py（スライスによる 5 点差分）

:download:`perf_vectorize.py をダウンロード <../examples/ch16_practice/perf_vectorize.py>`

.. literalinclude:: _generated/outputs/perf_vectorize.txt
   :language: text

計算時間は計算機や他の負荷によって変わるので、上の値は\ **目安**\ である（この出力はビルドのたびに変わりうる）。それでも、ループとベクトル化の間には 2 桁程度の差があるのが普通である。``timeit`` は同じ計算を何度もくり返して最短の時間をとるので、1 回だけ測るより安定した値が得られる。結果が 3 通りで一致することを最初に確かめている点にも注意してほしい。高速化は結果を変えてはならず、変えていないことを確かめてから時間を比べる。

ループを避けられない計算（時間発展の各ステップなど）は、ループの中身をベクトル化すれば十分なことが多い。それでも遅い場合は、Numba や Cython でループをコンパイルする方法があるが、本書の範囲を超える。

プロファイリング
^^^^^^^^^^^^^^^^

プログラムのどこに時間がかかっているかを測るのが\ **プロファイリング**\ （profiling）である。Python 標準の ``cProfile`` を使うと、関数ごとの呼び出し回数と時間が分かる。コマンドラインからは次のように使う。

.. code-block:: text
   :linenos:

   python -m cProfile -s cumtime heat_2d.py

``-s cumtime`` は、その関数から呼んだ関数を含めた累積時間の順に並べる指定である。サンプルでは ``cProfile.Profile`` をプログラムの中で使い、累積時間の多い関数を表示した。ほぼすべての時間が ``laplace_loop`` で使われているので、改善すべきはこの関数だと分かる。経験的に、プログラムの実行時間の大部分はごく一部のコードで使われる。その部分を見つけてから改善するのが効率的である。

.. _ch16-case1:

総合演習 1: 振り子と惑星軌道
----------------------------

非線形振り子の周期
^^^^^^^^^^^^^^^^^^

無次元化した振り子の方程式 :eq:`eq-ch16-pendulum` は、振幅が小さければ :math:`\sin\theta \approx \theta` として単振動になり、周期は :math:`2\pi` である。振幅 :math:`\theta_0` が大きくなると周期は長くなる。エネルギー保存 :math:`\dot{\theta}^2/2 - \cos\theta = -\cos\theta_0` から :math:`\dot{\theta}` を求めて積分すると、周期は第 1 種完全楕円積分 :math:`K` を使って

.. math::
   :label: eq-ch16-period

   T = 4 K(m), \qquad m = \sin^2\frac{\theta_0}{2}, \qquad K(m) = \int_0^{\pi/2} \frac{d\phi}{\sqrt{1 - m \sin^2\phi}}

と表される。SciPy の ``scipy.special.ellipk`` は引数にパラメータ :math:`m`\ （母数 :math:`k` の 2 乗）をとる。文献によっては :math:`K(k)` と母数で書くので、取り違えに注意する。

数値解では、:math:`\theta(0) = \theta_0`、:math:`\dot{\theta}(0) = 0` から出発し、:math:`\theta` が初めて 0 を横切る時刻（周期の 4 分の 1）を ``solve_ivp`` のイベント検出（:ref:`12 章 <ch12>`）で求める。

.. literalinclude:: ../examples/ch16_practice/pendulum.py
   :language: python
   :pyobject: period_numerical
   :linenos:
   :caption: pendulum.py（イベント検出による周期の計算）

:download:`pendulum.py をダウンロード <../examples/ch16_practice/pendulum.py>`

.. literalinclude:: _generated/outputs/pendulum.txt
   :language: text

数値解と厳密解は相対差 :math:`10^{-11}` 以下で一致している。これは数値解の検証であると同時に、:math:`m` と :math:`k` を取り違えていないことの確認にもなっている。小振幅の近似 :math:`T \approx 2\pi(1 + \theta_0^2/16)` は 30 度までは 0.1 % 以内で正しいが、90 度では 2 % 以上ずれる。振幅が 180 度（真上）に近づくと周期は対数的に発散する。:numref:`fig-ch16-pendulum` の右図は位相図である。保存量 :math:`E = \omega^2/2 - \cos\theta` の等高線が軌道になり、:math:`E < 1` の閉じた曲線が振動、:math:`E > 1` の波打つ曲線が回転、その境界 :math:`E = 1`\ （セパラトリクス）が真上で止まる運動に対応する。セパラトリクスの近くでは周期が非常に長くなり、刻み幅の制御が重要になる。

.. figure:: _generated/images/fig_ch16_pendulum.svg
   :name: fig-ch16-pendulum
   :width: 100%

   非線形振り子の周期の振幅依存性（左）と位相図（右）

ケプラー問題
^^^^^^^^^^^^

太陽のまわりの惑星の運動（2 体問題）は、無次元化すると

.. math::
   :label: eq-ch16-kepler

   \ddot{\bm{q}} = -\frac{\bm{q}}{|\bm{q}|^3}, \qquad E = \frac{1}{2} |\dot{\bm{q}}|^2 - \frac{1}{|\bm{q}|}, \qquad L = q_x \dot{q}_y - q_y \dot{q}_x

となる。エネルギー :math:`E` と角運動量 :math:`L` が保存され、厳密解は楕円軌道である。近日点の方向を表すルンゲ・レンツ・ベクトル :math:`\bm{A} = \dot{\bm{q}} \times \bm{L} - \bm{q}/|\bm{q}|` も保存されるので、楕円は空間に固定され、回転（歳差）しない。軌道長半径 :math:`a = 1`、離心率 :math:`e = 0.6` とし、近日点 :math:`\bm{q} = (1 - e, 0)`、:math:`\dot{\bm{q}} = (0, \sqrt{(1 + e)/(1 - e)})` から出発する。このとき :math:`E = -1/2`、:math:`L = \sqrt{1 - e^2} = 0.8`、周期は :math:`2\pi` である。近日点では速さが 2、遠日点では 0.5 と大きく変わるので、固定刻み幅では近日点付近の精度が問題になる。

:ref:`12 章 <ch12>`\ のオイラー法・4 次のルンゲ・クッタ法（RK4）・速度 Verlet 法を比べる。速度 Verlet 法は

.. literalinclude:: ../examples/ch16_practice/kepler.py
   :language: python
   :pyobject: verlet_step
   :linenos:
   :caption: kepler.py（速度 Verlet 法の 1 ステップ）

:download:`kepler.py をダウンロード <../examples/ch16_practice/kepler.py>`

と書ける。関数 1 回の評価（加速度の計算）で 1 ステップ進めるので、1 ステップに 4 回の評価が要る RK4 より安い。実行結果を示す。

.. literalinclude:: _generated/outputs/kepler.txt
   :language: text

刻み幅 :math:`T/500` で 10 周期計算した結果を見ると、3 つの手法の性格の違いがはっきり分かる（:numref:`fig-ch16-kepler-orbits`、:numref:`fig-ch16-kepler-invariants`）。

- **オイラー法**\ はエネルギーが単調に増え続け（:math:`-0.5 \to -0.095`）、軌道は外側に広がって 10 周期後には位置が完全にずれる。近日点を通るたびにエネルギーが跳ね上がる。オイラー法は 1 次の手法であるうえ、このような振動的な系ではエネルギーを系統的に増やす性質がある（:ref:`12 章 <ch12>`\ の安定領域の外側に固有値がある状況に対応する）。
- **RK4** はエネルギーの誤差が :math:`3 \times 10^{-7}` と非常に小さいが、誤差は時間にほぼ比例してゆっくり増え続ける（エネルギーが減っていく）。短い時間なら最も高精度だが、非常に長い時間の計算では誤差が蓄積する。
- **Verlet 法**\ はエネルギーの誤差が :math:`10^{-4}` 程度と RK4 より大きいが、増え続けることはなく、周期的に振動して有界に保たれる。角運動量は丸め誤差の範囲（:math:`10^{-14}`）で保存される。これはシンプレクティック積分法（:ref:`12 章 <ch12>`）の特徴である。一方で、近日点の方向は 1 周ごとに一定の角度だけずれ、10 周期で約 0.55 度回転する（軌道の歳差）。この位相の誤差のため、10 周期後の位置の誤差は 0.21 と RK4 よりずっと大きい。

.. figure:: _generated/images/fig_ch16_kepler_orbits.svg
   :name: fig-ch16-kepler-orbits
   :width: 100%

   3 つの手法で 10 周期計算した軌道（刻み幅 :math:`T/200`）。破線は厳密な楕円軌道

.. figure:: _generated/images/fig_ch16_kepler_invariants.svg
   :name: fig-ch16-kepler-invariants
   :width: 100%

   エネルギーの誤差（左）と近日点の方向の変化（右）。刻み幅 :math:`T/500`、20 周期

次の動画は、刻み幅 :math:`T/200` で 10 周期の軌道が伸びていく様子である。オイラー法の軌道はすぐに外側へ飛び出し、Verlet 法の軌道は形を保ったままゆっくり回転し、RK4 は厳密な軌道にほぼ重なる。

.. raw:: html

   <div class="video-figure"><video controls loop muted playsinline preload="metadata" src="_static/anim_ch16_kepler.mp4"></video><p>動画: ケプラー問題の軌道（左: オイラー法、中: RK4、右: Verlet 法）</p></div>

どの手法がよいかは目的による。数周期の軌道を高い精度で求めたいなら RK4 や、許容誤差を厳しくした ``solve_ivp`` がよい。太陽系の長期安定性のように何百万周期も計算し、軌道の形（エネルギーなど）の統計的な性質が重要な場合は、シンプレクティック積分法が適している。いずれにしても、1 つの量だけを見て判断してはならない。

参照解と収束試験
^^^^^^^^^^^^^^^^

厳密解が分からない問題では、非常に厳しい許容誤差で解いた解を\ **参照解**\ として使う。ここでは ``solve_ivp`` の DOP853（8 次の埋め込み型ルンゲ・クッタ法）を ``rtol = atol = 1e-12`` で使った。ケプラー問題では整数周期後に初期位置に戻るという厳密な性質があるので、参照解自身の誤差も確かめられ、10 周期後で :math:`3 \times 10^{-9}` であった。参照解の誤差は、比べる数値解の誤差より十分小さくなければならない。

収束試験として、1 周期後の位置の誤差を刻み幅を変えて調べた（:numref:`fig-ch16-kepler-convergence`）。RK4 と Verlet 法は早くから理論どおりの次数 4 と 2 を示す。オイラー法は 1 周期に 256 ステップでは誤差が 3.7 と軌道の大きさを超えており、次数がほぼ 1 になるのは数千ステップ以上からである。粗い刻み幅で測った次数を信じてはならない例である。RK4 の最も細かい刻み幅では誤差が :math:`10^{-12}` に近づき、丸め誤差の影響が見え始めている。

.. figure:: _generated/images/fig_ch16_kepler_convergence.svg
   :name: fig-ch16-kepler-convergence
   :width: 80%

   ケプラー問題の収束試験（1 周期後の位置の誤差）

刻み幅の制御
^^^^^^^^^^^^

固定刻み幅では、最も厳しい近日点付近に合わせて刻み幅を決めることになり、遠日点付近では無駄が多い。``solve_ivp`` の RK45 は、:ref:`12 章 <ch12>`\ の埋め込み型ルンゲ・クッタ法による誤差推定で刻み幅を自動的に変える。実行結果の最後の 2 行のとおり、``rtol = 1e-9`` では最小の刻み幅（近日点付近）と最大の刻み幅（遠日点付近）に約 30 倍の差があり、118 ステップで 1 周期の位置の誤差 :math:`1.6 \times 10^{-7}` を達成している。固定刻み幅の RK4 で同程度の精度を得るには 1 周期に約 1000 ステップ（4000 回の関数評価）が必要なので、刻み幅の制御の効果は大きい。離心率が大きいほどこの差は広がる。ただし、刻み幅を変えるとシンプレクティック性は失われるので、長時間の計算でエネルギーの誤差が有界に保たれる性質は期待できない。

.. _ch16-case2:

総合演習 2: 2 次元熱伝導
------------------------

問題の設定
^^^^^^^^^^

無次元化した 2 次元の熱伝導方程式

.. math::
   :label: eq-ch16-heat2d

   \frac{\partial u}{\partial t} = \frac{\partial^2 u}{\partial x^2} + \frac{\partial^2 u}{\partial y^2} \qquad (0 < x, y < 1)

を考える。例題は、最初に温度 0 の正方形の板の上の辺（:math:`y = 1`）だけを温度 1 に保ち、ほかの 3 辺を温度 0 に保つ問題とする。:ref:`14 章 <ch14>`\ と同じく、各方向に内部の点を :math:`n` 個とる等間隔の格子（:math:`h = 1/(n + 1)`）で、ラプラシアンを 5 点差分で近似する。境界の値を含めた配列 ``U[j, i]``\ （:math:`j` が :math:`y` 方向、:math:`i` が :math:`x` 方向の番号）で温度を表す。

陽解法と安定条件
^^^^^^^^^^^^^^^^

陽解法（FTCS）は配列のスライスで 1 行で書ける。

.. literalinclude:: ../examples/ch16_practice/heat_2d.py
   :language: python
   :pyobject: ftcs_step
   :linenos:
   :caption: heat_2d.py（陽解法の 1 ステップ）

:download:`heat_2d.py をダウンロード <../examples/ch16_practice/heat_2d.py>`

:math:`r = \Delta t / h^2` とする。:ref:`14 章 <ch14>`\ のフォン・ノイマンの安定性解析を 2 次元に拡張すると、波数 :math:`(\xi, \eta)` のフーリエモードの増幅率は

.. math::
   :label: eq-ch16-ftcs-amp

   G = 1 - 4r \left( \sin^2\frac{\xi h}{2} + \sin^2\frac{\eta h}{2} \right)

となる。:math:`|G| \le 1` がすべてのモードで成り立つ条件は :math:`8r \le 2`、すなわち :math:`r \le 1/4` である（:ref:`問 16.4 <ex-ch16-4>`）。1 次元の :math:`r \le 1/2` より厳しく、:math:`d` 次元では :math:`r \le 1/(2d)` になる。実行結果の 1 番目のとおり、:math:`r = 0.25` では温度が 0 から 1 の範囲に収まるが、:math:`r = 0.26` では 400 ステップで :math:`10^{7}`、:math:`r = 0.30` では :math:`10^{52}` に増大して破綻する。わずか 4 % 安定条件を超えただけで破綻することに注意してほしい。

陰解法と疎行列
^^^^^^^^^^^^^^

陰解法は、内部の :math:`N = n^2` 点の値を 1 本のベクトル :math:`\bm{u}` に並べ、5 点差分のラプラシアンを疎行列 :math:`L` で表して書く。境界の値の寄与をベクトル :math:`\bm{b}` にまとめると、θ 法は

.. math::
   :label: eq-ch16-theta

   (I - \theta \Delta t L) \bm{u}^{k+1} = (I + (1 - \theta) \Delta t L) \bm{u}^{k} + \Delta t \bm{b}

となる。:math:`\theta = 1` が後退オイラー法、:math:`\theta = 1/2` がクランク・ニコルソン法である（:ref:`14 章 <ch14>`）。どちらも任意の :math:`\Delta t` で安定である。:math:`L` は ``scipy.sparse.kron`` を使って 1 次元の差分行列から組み立てられる（:ref:`6 章 <ch06>`）。左辺の行列は時間によらないので、``scipy.sparse.linalg.splu`` で最初に 1 回だけ LU 分解しておき、各ステップでは ``solve`` で前進・後退代入だけを行う。

.. literalinclude:: ../examples/ch16_practice/heat_2d.py
   :language: python
   :pyobject: theta_stepper
   :linenos:
   :caption: heat_2d.py（θ 法の 1 ステップを作る）

ステップごとに ``spsolve`` を呼ぶと毎回分解からやり直すので、時間発展では分解の再利用が大きな差になる。2 次元の別の陰解法として **ADI 法**\ （交互方向陰解法、alternating direction implicit method）もよく使われる。半ステップごとに :math:`x` 方向だけ、:math:`y` 方向だけを陰的に扱う方法で、各半ステップは三重対角行列の連立方程式（:ref:`5 章 <ch05>`\ のトーマス法で :math:`O(N)`）に帰着する。疎行列の LU 分解を使わずに無条件安定な 2 次精度の解法が得られるが、本書では扱わない。

収束試験
^^^^^^^^

厳密解 :math:`u = \sin(\pi x) \sin(\pi y) e^{-2\pi^2 t}`\ （境界で 0）を初期値として与え、:math:`t = 0.05` での最大誤差を格子を細かくしながら調べた。時間刻みは、FTCS では安定限界 :math:`\Delta t = h^2/4`、陰解法では :math:`\Delta t = h/4` とした。

.. literalinclude:: _generated/outputs/heat_2d.txt
   :language: text

FTCS とクランク・ニコルソン法は次数 2、後退オイラー法は次数 1 となった（:numref:`fig-ch16-heat2d-convergence`）。後退オイラー法の誤差は :math:`O(\Delta t + h^2)` で、:math:`\Delta t \propto h` としたので時間の誤差 :math:`O(h)` が支配している。空間の離散化が 2 次でも、全体の次数は最も低い部分で決まる。後退オイラー法で 2 次の収束を得るには :math:`\Delta t \propto h^2` とする必要があり、そうすると陽解法と同じくステップ数が :math:`O(n^2)` になって陰解法の利点が薄れる。クランク・ニコルソン法は時間についても 2 次なので、:math:`\Delta t \propto h` のまま 2 次の精度が得られる。ステップ数で比べると、:math:`h = 1/128` で FTCS は 3277 ステップ、クランク・ニコルソン法は 26 ステップである。

.. figure:: _generated/images/fig_ch16_heat2d_convergence.svg
   :name: fig-ch16-heat2d-convergence
   :width: 80%

   2 次元熱伝導の収束試験（厳密解との最大誤差）

ただし、クランク・ニコルソン法は A 安定だが L 安定ではないので、初期値や境界の値に不連続がある問題で :math:`\Delta t / h^2` が大きいと、高い波数の成分が減衰せずに符号を変えながら残り、解に細かい振動が現れる。例題（上の辺だけ温度 1 という不連続な境界）の時間発展では、この理由から後退オイラー法を使った。必要なら、最初の数ステップだけ後退オイラー法を使ってからクランク・ニコルソン法に切り替える方法もある。

定常状態とラプラス方程式
^^^^^^^^^^^^^^^^^^^^^^^^

十分に時間がたつと温度は変化しなくなり、:math:`\partial u / \partial t = 0` の\ **定常状態**\ に達する。定常解はラプラス方程式 :math:`\Delta u = 0`\ （湧き出しがあればポアソン方程式）の解であり、:ref:`14 章 <ch14>`\ の 5 点差分と疎行列の直接法で直接求められる。時間発展の解が定常解に近づくことは、2 つの独立な計算の結果が一致することの確認になる。実行結果の 3 番目のとおり、後退オイラー法の解と定常解の差は指数関数的に減り、:math:`t = 2` で丸め誤差の水準に達する。減衰の速さは最も遅いモード :math:`\sin(\pi x)\sin(\pi y)` の減衰率 :math:`2\pi^2 \approx 19.7` で決まる。また、4 つの辺のうち 1 辺だけを温度 1 にした問題の解を 4 辺について足し合わせると、全辺が温度 1 の問題（解は至る所 1）になるので、対称性から定常解の中心の温度は 1/4 である。数値解でも 0.250000 となり、これも簡単な検証になる。

:numref:`fig-ch16-heat2d-snapshots` は温度分布の時間変化である。熱は上の辺から内部へ広がり、:math:`t = 0.2` ではほぼ定常解の形になっている。

.. figure:: _generated/images/fig_ch16_heat2d_snapshots.png
   :name: fig-ch16-heat2d-snapshots
   :width: 100%

   上の辺を温度 1 に保った板の温度分布（後退オイラー法、:math:`h = 1/64`、:math:`\Delta t = 0.001`）。白線は温度 0.1、0.25、0.5 の等温線

次の動画は同じ計算の時間発展で、右側に中心線 :math:`x = 1/2` 上の温度を定常解（破線）と並べて示した。

.. raw:: html

   <div class="video-figure"><video controls loop muted playsinline preload="metadata" src="_static/anim_ch16_heat2d.mp4"></video><p>動画: 2 次元熱伝導の温度分布の時間変化（左: 温度分布、右: 中心線上の温度）</p></div>

.. _ch16-flowchart:

手法の選び方のまとめ
--------------------

本書で扱った手法を、問題の種類から選ぶためのフローチャートにまとめる（:numref:`fig-ch16-flowchart`）。どの場面でも、最初はライブラリ（NumPy・SciPy）の標準的な関数を使い、結果を検証してから必要に応じて手法を変える、という順序が基本である。

.. graphviz::
   :caption: 問題の種類から手法を選ぶフローチャート（括弧内は章）
   :name: fig-ch16-flowchart

   digraph methods {
     rankdir=LR;
     node [shape=box, style="rounded,filled", fillcolor="#eef4fb", fontsize=11];
     edge [fontsize=10];
     start [label="解きたい問題", shape=ellipse, fillcolor="#fde8d0"];
     nl [label="非線形方程式\nf(x) = 0"];
     lin [label="連立一次方程式\nAx = b"];
     eig [label="固有値問題"];
     fit [label="データの補間・近似"];
     cal [label="微分・積分"];
     ode [label="常微分方程式"];
     pde [label="偏微分方程式"];
     opt [label="最適化"];
     start -> {nl lin eig fit cal ode pde opt};
     nl1 [label="1 変数・区間あり: brentq（4 章）"];
     nl2 [label="多変数: root、ニュートン法（4 章）"];
     nl -> nl1; nl -> nl2;
     lin1 [label="密・中規模: linalg.solve、LU・コレスキー（5 章）"];
     lin2 [label="帯行列: solve_banded（5 章）"];
     lin3 [label="大規模疎・対称正定値: CG + 前処理（6 章）"];
     lin4 [label="大規模疎・非対称: spsolve、GMRES（6 章）"];
     lin -> {lin1 lin2 lin3 lin4};
     eig1 [label="密: eigh（対称）・eig（7 章）"];
     eig2 [label="大規模疎・一部: eigsh（7 章）"];
     eig -> {eig1 eig2};
     fit1 [label="点を通す: スプライン（8 章）"];
     fit2 [label="誤差を含むデータ: 最小二乗・QR・SVD（9 章）"];
     fit3 [label="非線形モデル: curve_fit（9 章）"];
     fit -> {fit1 fit2 fit3};
     cal1 [label="微分: 中心差分・複素ステップ・自動微分（10 章）"];
     cal2 [label="低次元の積分: quad、ガウス求積（11 章）"];
     cal3 [label="高次元の積分: モンテカルロ・準モンテカルロ（15 章）"];
     cal -> {cal1 cal2 cal3};
     ode1 [label="初期値問題・硬くない: solve_ivp RK45・DOP853（12 章）"];
     ode2 [label="初期値問題・硬い: Radau・BDF（12 章）"];
     ode3 [label="長時間の保存系: Verlet 法（12・16 章）"];
     ode4 [label="境界値問題: 差分法・solve_bvp（13 章）"];
     ode -> {ode1 ode2 ode3 ode4};
     pde1 [label="楕円型: 5 点差分 + 疎行列の解法（14 章）"];
     pde2 [label="放物型: 陰解法（CN）・線の方法（14・16 章）"];
     pde3 [label="双曲型: 風上差分・CFL 条件（14 章）"];
     pde -> {pde1 pde2 pde3};
     opt1 [label="1 変数: minimize_scalar（15 章）"];
     opt2 [label="滑らか・勾配あり: BFGS・L-BFGS-B（15 章）"];
     opt3 [label="制約付き: SLSQP・trust-constr（15 章）"];
     opt4 [label="勾配なし・大域的: Nelder-Mead・differential_evolution（15 章）"];
     opt -> {opt1 opt2 opt3 opt4};
   }

フローチャートは出発点にすぎない。手法を選んだ後には、本章で述べたように、(1) 無次元化して変数の大きさをそろえる、(2) 厳密解・製造解で次数を確かめる、(3) 収束試験と保存量で結果を確かめる、(4) 計算量を見積もり、必要なら手法を変える、という手順をくり返す。どの手法にも失敗する場面があり、その多くは誤差・安定性・計算量のいずれかの観点で説明できる。本書全体を通じて身に付けてほしいのは、個々の公式よりもこの見方である。

.. _ch16-further:

さらに学ぶために
----------------

本書は数値解析の入口にあたる。ここでは、本書で扱わなかった、あるいは入口だけを紹介した話題と、それを学ぶための代表的な文献を挙げる。

- **数値線形代数** : 行列の分解の安定性や反復法の理論を深く学ぶには、Trefethen と Bau の *Numerical Linear Algebra*\ （SIAM, 1997）が読みやすく、Golub と Van Loan の *Matrix Computations*\ （第 4 版、Johns Hopkins University Press, 2013）が標準的な参考書である。大規模疎行列の反復法と前処理は Saad の *Iterative Methods for Sparse Linear Systems*\ （第 2 版、SIAM, 2003）に詳しい。
- **丸め誤差の解析** : Higham の *Accuracy and Stability of Numerical Algorithms*\ （第 2 版、SIAM, 2002）は、本書の :ref:`2 章 <ch02>`\ と :ref:`3 章 <ch03>`\ の内容を厳密に扱っている。
- **常微分方程式** : Hairer・Nørsett・Wanner の *Solving Ordinary Differential Equations I*\ （Springer）と Hairer・Wanner の *II*\ （硬い問題）が網羅的である。シンプレクティック積分法など構造を保つ解法は Hairer・Lubich・Wanner の *Geometric Numerical Integration*\ （第 2 版、Springer, 2006）で学べる。
- **偏微分方程式** : 差分法は LeVeque の *Finite Difference Methods for Ordinary and Partial Differential Equations*\ （SIAM, 2007）、双曲型方程式の有限体積法は同じ著者の *Finite Volume Methods for Hyperbolic Problems*\ （Cambridge University Press, 2002）が定番である。複雑な形状を扱う有限要素法や、滑らかな問題で非常に高い精度を与えるスペクトル法（Trefethen の *Spectral Methods in MATLAB*、SIAM, 2000）、大規模な楕円型方程式を :math:`O(N)` で解くマルチグリッド法（Briggs・Henson・McCormick の *A Multigrid Tutorial*、第 2 版、SIAM, 2000）も重要な発展である。
- **最適化** : Nocedal と Wright の *Numerical Optimization*\ （第 2 版、Springer, 2006）が、直線探索・信頼領域法・準ニュートン法・制約付き最適化を体系的に扱っている。
- **モンテカルロ法** : Owen の *Monte Carlo theory, methods and examples*\ （2013 年から著者の Web ページで公開されている）が、分散減少法や準モンテカルロ法を詳しく扱う。マルコフ連鎖モンテカルロ法（MCMC）は統計や物理で広く使われる発展的な話題である。
- **検証と妥当性確認** : Oberkampf と Roy の *Verification and Validation in Scientific Computing*\ （Cambridge University Press, 2010）が、製造解の方法や解の検証を含めて詳しい。
- **ライブラリと高速化** : 本書のサンプルが使った NumPy と SciPy の公式文書（https://numpy.org/doc/、https://docs.scipy.org/doc/scipy/）は、各関数の手法と引数の意味を確かめる一次資料である。Python のループを高速化する Numba や Cython、自動微分と GPU 計算を備えた JAX、大規模並列計算のための PETSc（petsc4py）や MPI（mpi4py）、有限要素法の FEniCS などは、本書の次の段階で役に立つ道具である。

いずれの方向に進む場合でも、新しい手法に出会ったら、本書で行ってきたように「何次の誤差か、どこで不安定になるか、計算量はいくらか」を問い、小さな問題で実装して収束試験を行ってほしい。それが数値計算の結果を信頼するための最も確かな方法である。

まとめ
------

- 無次元化によって方程式のパラメータが減り、変数の大きさがそろい、時間刻みや格子幅の見当が付く。
- 検証（方程式を正しく解いているか）と妥当性確認（正しい方程式か）を区別し、検証を先に行う。製造解の方法を使えば、厳密解の無い方程式でもプログラムの誤りを次数の不一致として検出できる。
- 収束試験では漸近領域に入っているか、丸め誤差が支配していないか、時間と空間のどちらの誤差を見ているかに注意する。保存量の確認は有用だが、それだけでは十分でない。
- 性能はまず計算量を見積もり、プロファイリングで遅い部分を特定してから改善する。Python ではベクトル化の効果が大きい。計算時間は環境依存の目安として扱う。
- ケプラー問題では、オイラー法はエネルギーが増え続け、RK4 は高精度だが誤差がゆっくり蓄積し、Verlet 法はエネルギーの誤差が有界で角運動量を保存するが軌道が歳差する。目的に応じて手法を選び、刻み幅制御を活用する。
- 2 次元熱伝導では、陽解法は :math:`\Delta t \le h^2/4` の制約のため計算量が :math:`O(n^4)` になる。陰解法は疎行列の LU 分解を再利用して効率よく解け、クランク・ニコルソン法なら :math:`\Delta t \propto h` で 2 次の精度が得られる。定常解はラプラス（ポアソン）方程式の解と一致する。

確認問題
--------

.. _ex-ch16-1:

**問 16.1**\ （計算・導出）減衰振動の方程式 :math:`m \ddot{x} + c \dot{x} + k x = 0`、:math:`x(0) = X_0`、:math:`\dot{x}(0) = 0` を無次元化し、解の振る舞いを決める無次元数が 1 つだけであることを示せ。:ref:`→ 解答 <ans-ch16-1>`

.. _ex-ch16-2:

**問 16.2**\ （実装）\ :math:`-u'' = f`\ （:math:`0 < x < 1`）、:math:`u(0) = 0`、:math:`u'(1) = \beta` を差分法で解くプログラムを、右端のノイマン境界条件を (a) 片側差分 :math:`(u_n - u_{n-1})/h = \beta`、(b) 仮想点 :math:`u_{n+1} = u_{n-1} + 2h\beta` の 2 通りで実装し、製造解 :math:`u = e^x \sin(\pi x)` を使って収束の次数を調べよ。:ref:`→ 解答 <ans-ch16-2>`

.. _ex-ch16-3:

**問 16.3**\ （考察）ケプラー問題で、Verlet 法のエネルギーの誤差は 10 周期の間 :math:`2 \times 10^{-4}` 程度に保たれたのに、10 周期後の位置の誤差は 0.21 と大きかった。この理由を説明し、軌道計算の結果を評価するときに確かめるべき量を挙げよ。:ref:`→ 解答 <ans-ch16-3>`

.. _ex-ch16-4:

**問 16.4**\ （計算・導出）2 次元の熱伝導方程式 :math:`u_t = \alpha (u_{xx} + u_{yy})` の陽解法（FTCS）で、:math:`x` 方向と :math:`y` 方向の格子幅が :math:`h_x`、:math:`h_y` と異なる場合の安定条件を、フォン・ノイマンの方法で導け。また、:math:`h_x = h_y = h` で時刻 :math:`T` まで計算するときの計算量が :math:`h` を半分にすると何倍になるかを答えよ。:ref:`→ 解答 <ans-ch16-4>`

.. _ex-ch16-5:

**問 16.5**\ （実装）ケプラー問題（:math:`a = 1`）の周期を、``solve_ivp`` のイベント検出で測るプログラムを書け。離心率 :math:`e = 0, 0.6, 0.9`、手法 RK45 と DOP853、相対許容誤差 :math:`10^{-4}, 10^{-8}, 10^{-12}` について、厳密な周期 :math:`2\pi` との差と右辺の評価回数を比べよ。:ref:`→ 解答 <ans-ch16-5>`
