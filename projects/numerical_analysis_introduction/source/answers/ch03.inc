.. _ans-ch03:

条件数・安定性・収束
--------------------

.. _ans-ch03-1:

**問 3.1**\ （:ref:`問題に戻る <ex-ch03-1>`）

:math:`\kappa_f(x) = |x f'(x)/f(x)|` に代入する。

(1) :math:`f(x) = x^n`: :math:`\kappa = |x \cdot n x^{n-1} / x^n| = |n|`。:math:`x` によらず一定で、:math:`|n|` が大きいときだけ悪条件である。

(2) :math:`f(x) = e^x`: :math:`\kappa = |x|`。:math:`|x|` が大きいと悪条件になる。たとえば :math:`e^{100}` を求めるとき、:math:`x = 100` に相対誤差 :math:`u` があるだけで答えの相対誤差は :math:`100u` になる。

(3) :math:`f(x) = \log x`: :math:`\kappa = |x \cdot (1/x) / \log x| = 1/|\log x|`。:math:`x \approx 1`\ （答えが 0 に近い）で悪条件である。

(4) :math:`f(x) = \sin x`: :math:`\kappa = |x \cos x / \sin x| = |x \cot x|`。:math:`x \approx k\pi`\ （:math:`k \ne 0`）で悪条件になる。:math:`x \to 0` では :math:`\kappa \to 1` で良条件である。:math:`x` が大きい場合（たとえば :math:`x = 10^{10}`）も :math:`|x|` に比例して条件数が大きくなる。

(5) :math:`f(x) = \arcsin x`: :math:`f'(x) = 1/\sqrt{1 - x^2}` より :math:`\kappa = \dfrac{|x|}{\sqrt{1 - x^2}\,|\arcsin x|}`。:math:`|x| \to 1` で発散するので、:math:`x = \pm 1` の近くで悪条件である（グラフが垂直に近く、入力のわずかなずれで答えが大きく動く）。:math:`x \to 0` では :math:`\kappa \to 1` である。

.. _ans-ch03-2:

**問 3.2**\ （:ref:`問題に戻る <ex-ch03-2>`）

標準モデル（:ref:`2 章 <ch02>`\ の式 :eq:`eq-ch02-model`）より、:math:`|\delta| \le u` を満たす :math:`\delta` を使って

.. math::

   \mathrm{fl}(x + y) = (x + y)(1 + \delta) = \hat{x} + \hat{y}, \qquad \hat{x} = x(1 + \delta), \quad \hat{y} = y(1 + \delta)

と書ける。計算結果は、入力をそれぞれ相対的に :math:`u` 以下だけずらした :math:`\hat{x}, \hat{y}` の正確な和であり、相対後退誤差は :math:`u` 以下である。これはどんな :math:`x, y` についても成り立つので、足し算は後退安定である。

次に前進誤差を求める。入力 :math:`(x, y)` の各成分に相対誤差 :math:`\delta` 以下の摂動を加えたときの和の相対変化は、

.. math::

   \frac{|(\hat{x} + \hat{y}) - (x + y)|}{|x + y|} = \frac{|x\delta + y\delta|}{|x + y|} \le \frac{|x| + |y|}{|x + y|}\,|\delta|

と評価できる。係数 :math:`(|x| + |y|)/|x + y|` が足し算の条件数であり、後退誤差 :math:`u` を掛けて、前進誤差は :math:`\frac{|x| + |y|}{|x + y|}\,u` 以下になる（この例では :math:`|x\delta + y\delta| = |x + y||\delta|` なので実際の前進誤差は :math:`u` 以下だが、条件数による評価は入力の各成分が別々にずれる一般の場合の上限を与える）。

:math:`x` と :math:`y` が同符号なら条件数は 1 で、足し算は常に正確である。異符号で :math:`x \approx -y`\ （ほぼ等しい数の引き算）のとき条件数が大きくなる。入力 :math:`x, y` がそれ以前の計算の丸め誤差を含んでいれば、その誤差がこの条件数倍に拡大されて現れる。これが桁落ちであり、足し算というアルゴリズムが不安定なのではなく、引き算という問題が悪条件であることが原因である。

.. _ans-ch03-3:

**問 3.3**\ （:ref:`問題に戻る <ex-ch03-3>`）

誤差を計算し、:math:`10^2 \le n \le 10^6` の範囲で傾きを当てはめるプログラムは次のとおりである。

.. literalinclude:: ../examples/exercises/ex03_3_euler_number_order.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: ex03_3_euler_number_order.py

:download:`ex03_3_euler_number_order.py をダウンロード <../examples/exercises/ex03_3_euler_number_order.py>`

実行結果は次のとおりである（slope は 1 行上の点との間の傾き）。

.. literalinclude:: _generated/outputs/ex03_3_euler_number_order.txt
   :language: text

:math:`n \le 10^7` では誤差は :math:`e/(2n)` とよく一致し、当てはめた傾きは 0.9992 で、誤差は :math:`h = 1/n` について 1 次である。実際、:math:`\log a_n = n\log(1 + 1/n) = 1 - \frac{1}{2n} + O(n^{-2})` より :math:`a_n = e\left(1 - \frac{1}{2n} + O(n^{-2})\right)` となり、誤差は :math:`\frac{e}{2n}` である。

:math:`n \ge 10^8` で誤差が減らなくなるのは、:math:`1 + 1/n` を浮動小数点数に丸めるときの誤差のためである。:math:`1 + 1/n` は 1 に近いので、その丸めの絶対誤差 :math:`\varepsilon` は最大 :math:`u` 程度であり、これを :math:`n` 乗すると :math:`a_n` の相対誤差は約 :math:`n\varepsilon` になる（:math:`x^n` の条件数は :math:`n`。問 3.1 (1)）。したがって全体の誤差は :math:`\frac{e}{2n} + e\,n\,u` 程度で、:math:`n \approx 1/\sqrt{2u} \approx 7 \times 10^7` で最小になる。実行結果でも :math:`n = 10^8` 付近で誤差が最小（:math:`3 \times 10^{-8}`）になり、それより大きい :math:`n` では誤差がばらつきながら増える。:math:`n \ge 10^{16}` では :math:`1 + 1/n` が 1 に丸められ、:math:`a_n = 1` となる。:numref:`fig-ch03-order-loglog` と同じく、両対数グラフで傾きを読むときは丸め誤差が支配的になる範囲を除かなければならない。

.. _ans-ch03-4:

**問 3.4**\ （:ref:`問題に戻る <ex-ch03-4>`）

問題は 3 つある。

第一に、残差の値は方程式のスケールに依存する。:math:`f(x) = 10^{-12}(x^2 - 2)` では、:math:`x = 1` でさえ :math:`|f(1)| = 10^{-12} < 10^{-10}` なので、最初の近似値で止まってしまい、誤差 0.41 の答えを返す。逆に :math:`f` が大きな係数を持てば、:math:`|f(x)| < 10^{-10}` は丸め誤差のために達成できないかもしれない。

第二に、残差が小さくても誤差が小さいとは限らない。:math:`|x - x^*| \approx |f(x)|/|f'(x^*)|` であり、:math:`f'(x^*)` が小さいと誤差は大きい。:math:`f(x) = (x - 1)^3` は :math:`x^* = 1` が 3 重根で :math:`f'(1) = 0` なので、:math:`|f(x)| < 10^{-10}` は :math:`|x - 1| < 10^{-10/3} \approx 4.6 \times 10^{-4}` で満たされ、3 桁程度しか正しくない答えで止まる。

第三に、最大反復回数が無いので、収束しない場合（初期値が悪い、根が無いなど）にプログラムが終わらない。

改善案は、本文の ``newton_with_stopping`` のように、(1) 更新量による相対・絶対の条件 :math:`|x_{k+1} - x_k| \le \mathrm{atol} + \mathrm{rtol}\,|x_{k+1}|`\ （:math:`\mathrm{rtol}` は :math:`u` の数十倍以上）を主な条件とし、(2) 残差による条件を使うなら問題のスケール（たとえば :math:`|f(x_0)|` や :math:`f` を構成する項の大きさ）に対する相対値で決め、(3) 最大反復回数を設けて、止まった理由（収束したか否か）を返すことである。重根のように収束が遅い（1 次収束になる）場合は、更新量も誤差を過小評価するので、収束の様子（誤差の比）を確認することが望ましい。

.. _ans-ch03-5:

**問 3.5**\ （:ref:`問題に戻る <ex-ch03-5>`）

後ろ向きの漸化式のプログラムは次のとおりである。

.. literalinclude:: ../examples/exercises/ex03_5_backward_recurrence.py
   :language: python
   :pyobject: backward_recurrence
   :linenos:
   :caption: ex03_5_backward_recurrence.py（後ろ向きの漸化式）

:download:`ex03_5_backward_recurrence.py をダウンロード <../examples/exercises/ex03_5_backward_recurrence.py>`

実行結果は次のとおりである。

.. literalinclude:: _generated/outputs/ex03_5_backward_recurrence.txt
   :language: text

前向きの漸化式では :math:`-30` という無意味な値になるのに対し、後ろ向きの漸化式は :math:`N = 30` で誤差 :math:`3 \times 10^{-16}`、:math:`N = 40` で :math:`7 \times 10^{-18}` と、倍精度の限界まで正しい値を与える。

理由は誤差の伝わり方にある。:math:`I_{n-1} = (1 - I_n)/n` では、:math:`I_n` の誤差 :math:`\varepsilon_n` は :math:`\varepsilon_{n-1} = -\varepsilon_n/n` と :math:`1/n` 倍に縮む。出発値 :math:`I_N = 0` の誤差は真値 :math:`I_N < 1/(N + 1)` 以下なので、:math:`I_{20}` での誤差は

.. math::

   |\varepsilon_{20}| = \frac{|\varepsilon_N|}{N (N - 1) \cdots 21} < \frac{20!}{(N + 1)!}

で抑えられる。:math:`N = 25` では約 :math:`6 \times 10^{-9}`、:math:`N = 30` では約 :math:`3 \times 10^{-16}` となり、実行結果とよく一致する。各ステップの丸め誤差も同じように縮むので蓄積しない。前向きの漸化式が誤差を :math:`n` 倍ずつ拡大するのとちょうど逆であり、同じ式でも使う向きによって安定にも不安定にもなる。このように、出発値が不正確でも誤差が縮む向きに漸化式を使う方法は、特殊関数（ベッセル関数など）の計算でも使われている。
