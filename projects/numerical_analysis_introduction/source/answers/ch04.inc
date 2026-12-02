.. _ans-ch04:

非線形方程式
------------

.. _ans-ch04-1:

**問 4.1**\ （:ref:`問題に戻る <ex-ch04-1>`）

:math:`f(x) = x^2 - a` では :math:`f'(x) = 2x` なので、ニュートン法の式 :eq:`eq-ch04-newton` は

.. math::

   x_{k+1} = x_k - \frac{x_k^2 - a}{2 x_k} = \frac{1}{2}\left(x_k + \frac{a}{x_k}\right)

となる。:math:`x_k` と :math:`a/x_k` の平均をとる形で、ヘロンの方法と呼ばれる。誤差は

.. math::

   e_{k+1} = x_{k+1} - \sqrt{a} = \frac{x_k^2 + a - 2\sqrt{a}\, x_k}{2 x_k} = \frac{(x_k - \sqrt{a})^2}{2 x_k} = \frac{e_k^2}{2 x_k}

である。:math:`x_k > 0` なら右辺は 0 以上なので :math:`x_{k+1} \ge \sqrt{a}` となる。したがって :math:`x_0 > 0` から始めると、:math:`x_0` が :math:`\sqrt{a}` より小さくても、:math:`k \ge 1` では常に :math:`x_k \ge \sqrt{a} > 0` である。このとき :math:`e_k \ge 0` かつ :math:`e_k / (2 x_k) = (x_k - \sqrt{a})/(2 x_k) < 1/2` なので、:math:`e_{k+1} = e_k \cdot e_k / (2 x_k) < e_k / 2` が成り立ち、誤差は上から単調に減って必ず収束する。解の近くでは :math:`x_k \approx \sqrt{a}` なので :math:`e_{k+1} \approx e_k^2 / (2\sqrt{a})` となり、本文の誤差定数 :math:`|f''/(2f')| = 1/(2\sqrt{a})` と一致する（:math:`a = 2` なら 0.3536）。

.. _ans-ch04-2:

**問 4.2**\ （:ref:`問題に戻る <ex-ch04-2>`）

式 :eq:`eq-ch04-bisection-error` より、:math:`k` 回目の中点の誤差は :math:`4/2^k` 以下である。:math:`4/2^k \le 10^{-8}` となる条件は :math:`k \ge \log_2(4 \times 10^8) \approx 28.6` なので、中点を 29 回計算すればよい。

倍精度の浮動小数点数は区間 :math:`[1, 2)` に :math:`2^{-52}` の間隔で並んでいる（:ref:`2 章 <ch02>`）。区間 :math:`[1, 2]` から始めると、:math:`k` 回の二分の後の区間の幅は :math:`2^{-k}` なので、約 52 回で区間の両端が隣り合う浮動小数点数になる。その後は中点 :math:`a + (b - a)/2` が丸められて :math:`a` か :math:`b` に一致し、区間はそれ以上縮まない。したがって二分法の許容誤差を :math:`\eps |x^*|` より小さく設定しても意味が無く、停止条件が満たされないまま反復回数の上限に達してしまう。本文の実装のように、区間の幅に対する許容誤差は解の大きさに見合った値（例えば :math:`10^{-15}` 程度以上）にする。

.. _ans-ch04-3:

**問 4.3**\ （:ref:`問題に戻る <ex-ch04-3>`）

解を :math:`x^* \approx 1.3247` とすると :math:`x^{*2} \approx 1.7549` である。

- :math:`g_1(x) = x^3 - 1` では :math:`g_1'(x^*) = 3 x^{*2} \approx 5.26 > 1` なので、解のどれほど近くから出発しても誤差は 1 回ごとに約 5 倍に拡大し、収束しない。
- :math:`g_2(x) = (x + 1)^{1/3}` では :math:`g_2'(x) = \frac{1}{3}(x + 1)^{-2/3}` である。:math:`x^*` は :math:`(x^* + 1)^{1/3} = x^*` を満たすので :math:`(x^* + 1)^{2/3} = x^{*2}` となり、:math:`g_2'(x^*) = 1/(3 x^{*2}) \approx 0.19` である。:math:`0 < g_2'(x^*) < 1` なので収束し、誤差は 1 回ごとに約 0.19 倍（同じ側から単調に）縮む。10 回で約 7 桁、20 回で約 14 桁の精度が得られる見込みである。

:math:`g_1` と :math:`g_2` は互いに逆関数の関係にあり、:math:`g_2'(x^*) = 1/g_1'(x^*)` となっている。一方の書き換えで発散するとき、逆関数の形に書き換えると収束する、というのは不動点反復でよく使う工夫である。

.. _ans-ch04-4:

**問 4.4**\ （:ref:`問題に戻る <ex-ch04-4>`）

重複度 :math:`m` を引数にとるニュートン法を実装し、:math:`m = 1`\ （通常のニュートン法）と :math:`m = 2` で比べる。

.. literalinclude:: ../examples/exercises/ex04_4_modified_newton.py
   :language: python
   :pyobject: newton_multiplicity
   :linenos:
   :caption: ex04_4_modified_newton.py（修正ニュートン法）

:download:`ex04_4_modified_newton.py をダウンロード <../examples/exercises/ex04_4_modified_newton.py>`

.. literalinclude:: _generated/outputs/ex04_4_modified_newton.txt
   :language: text

通常のニュートン法では :math:`e_k/e_{k-1}` が :math:`1/2` に近づき（1 次収束）、:math:`e_k/e_{k-1}^2` は増え続ける。修正ニュートン法では :math:`e_k/e_{k-1}^2` が一定値 0.1664 付近に落ち着き、2 次収束している。4 回で誤差が :math:`10^{-14}` 以下になった。

理論値を求める。:math:`e = x - 1`、:math:`h(x) = x + 2` とおくと :math:`f = e^2 h`、:math:`f' = 2 e h + e^2 h'` なので

.. math::

   x - 2\frac{f}{f'} - 1 = e - \frac{2 e h}{2h + e h'} = \frac{e^2 h'}{2h + e h'} \approx \frac{h'(1)}{2 h(1)}\, e^2

となる。:math:`h(1) = 3`、:math:`h'(1) = 1` から誤差定数は :math:`1/6 \approx 0.1667` であり、実験値 0.1664 とよく一致する。

.. _ans-ch04-5:

**問 4.5**\ （:ref:`問題に戻る <ex-ch04-5>`）

ヤコビ行列は

.. math::

   J(x, y) = \begin{pmatrix} 2x & 2y \\ e^x & 1 \end{pmatrix}

である。差分近似では :math:`j` 列目を :math:`(\bm{F}(\bm{x} + h_j \bm{e}_j) - \bm{F}(\bm{x}))/h_j` で計算する。

.. literalinclude:: ../examples/exercises/ex04_5_newton_fd_jacobian.py
   :language: python
   :pyobject: J_fd
   :linenos:
   :caption: ex04_5_newton_fd_jacobian.py（差分によるヤコビ行列）

:download:`ex04_5_newton_fd_jacobian.py をダウンロード <../examples/exercises/ex04_5_newton_fd_jacobian.py>`

.. literalinclude:: _generated/outputs/ex04_5_newton_fd_jacobian.txt
   :language: text

2 つの誤差の推移はほとんど同じで、どちらも 2 次収束している（違いは 3 回目の 4 桁目に現れる程度）。前進差分の誤差は刻み幅 :math:`h \approx \sqrt{\eps} \approx 1.5 \times 10^{-8}` 程度なので、近似したヤコビ行列の相対誤差も :math:`10^{-8}` 程度である。ヤコビ行列に誤差 :math:`E` があると、ニュートン法の誤差は :math:`\bm{e}_{k+1} \approx C \|\bm{e}_k\|^2 + O(\|E\|\,\|\bm{e}_k\|)` となり、2 次の項に 1 次の項が加わる。しかし 1 次の項の係数は :math:`10^{-8}` 程度と小さいので、誤差が :math:`10^{-8}` 程度以下になるまでは 2 次の項が支配的で、その先は 1 回で丸め誤差の水準に達してしまう。このため、実用上は差分近似のヤコビ行列でもニュートン法の速さはほとんど損なわれない。ただし関数の評価回数は 1 反復あたり :math:`n + 1` 回に増えるので、:math:`n` が大きく :math:`\bm{F}` の評価が高価な場合は準ニュートン法が有利になる。

.. _ans-ch04-6:

**問 4.6**\ （:ref:`問題に戻る <ex-ch04-6>`）

この問題では関数の評価 1 回が数分と高価なので、\ **評価回数を最小にしつつ確実に解を得る**\ ことが重要である。

- 二分法は必ず収束するが、区間の幅 10 から許容誤差 :math:`10^{-6}` まで絞るには :math:`\log_2 10^7 \approx 24` 回の評価が必要である。
- ニュートン法は導関数を差分で近似すると 1 反復に 2 回の評価が必要で、効率指数は :math:`\sqrt{2}` 程度に落ちる。さらに初期値によっては区間 :math:`[0, 10]` の外へ飛び出したり発散したりする恐れがある。差分の刻み幅の選び方も、シミュレーションの出力に含まれる誤差（反復計算の打ち切りなど）に左右される。
- 割線法は 1 反復 1 回の評価で次数 1.618 と効率が良いが、収束の保証が無い。
- ブレント法は囲い込み区間 :math:`[0, 10]` を保持したまま逆 2 次補間・割線法で速く収束し、うまくいかないときは二分法に切り替えるので収束が保証される。滑らかな :math:`f` なら評価回数は二分法の数分の 1 で済むことが多い。

したがって、ブレント法（``scipy.optimize.brentq``）を使うのが最もよい。加えて、シミュレーションの出力にはノイズ（数値誤差）が含まれることが多いので、許容誤差 ``xtol`` をそのノイズの水準より小さくしないように注意する。ノイズより細かく区間を絞ろうとすると、符号の判定がノイズで決まってしまい、評価回数だけが増える。
