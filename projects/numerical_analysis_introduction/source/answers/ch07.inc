.. _ans-ch07:

固有値問題
----------

.. _ans-ch07-1:

**問 7.1**\ （:ref:`問題に戻る <ex-ch07-1>`）

:math:`A - \sigma I` の固有値は :math:`\lambda_i - \sigma`\ （10 - σ, 9 - σ, 5 - σ, 3 - σ, 2 - σ, 1 - σ）で、固有ベクトルは :math:`A` と同じである。べき乗法で固有値 10 に収束するには :math:`|10 - \sigma|` が最大でなければならず、そのときの収束率（固有ベクトルの誤差が 1 回あたりに減る割合）は

.. math::

   r(\sigma) = \frac{\max_{i \ge 2}|\lambda_i - \sigma|}{|10 - \sigma|} = \frac{\max(|9 - \sigma|, |1 - \sigma|)}{10 - \sigma}

である（ほかの固有値は 1 と 9 の間にあるので、最大値は両端のどちらかで決まる）。:math:`\sigma \le 5` では :math:`r = (9 - \sigma)/(10 - \sigma)` で、:math:`\sigma` について単調に減少する（導関数は :math:`-1/(10-\sigma)^2 < 0`）。:math:`\sigma \ge 5` では :math:`r = (\sigma - 1)/(10 - \sigma)` で単調に増加する。したがって、:math:`|9 - \sigma| = |1 - \sigma|` となる :math:`\sigma = 5` で最小になり、:math:`r(5) = 4/5 = 0.8` である。シフトなし（:math:`\sigma = 0`）の :math:`r = 0.9` と比べると、反復回数は :math:`\ln 0.9/\ln 0.8 \approx 0.47` 倍、つまり約半分になる。

この方法の限界は、改善の幅が小さいことである。べき乗法で求められるのは :math:`A - \sigma I` の絶対値が最大の固有値なので、シフトしても求まるのは固有値の分布の両端（最大か最小）だけで、収束率は 1 に近い値までしか下がらない。:math:`\lambda_1` と :math:`\lambda_2` が近いと、どの :math:`\sigma` を選んでも :math:`r` は 1 に近い。逆反復法では、:math:`\sigma` を目的の固有値に近づけるほど収束率 :eq:`eq-ch07-inverse-rate` を 0 に近づけられ、内側の固有値も求められる。その代わり、連立方程式を解く手間がかかる。

.. _ans-ch07-2:

**問 7.2**\ （:ref:`問題に戻る <ex-ch07-2>`）

:math:`(\bm{v}\bm{v}^{\mathrm{T}})^{\mathrm{T}} = \bm{v}\bm{v}^{\mathrm{T}}` なので :math:`H^{\mathrm{T}} = H` である。さらに

.. math::

   H^{\mathrm{T}}H = H^2 = I - \frac{4\bm{v}\bm{v}^{\mathrm{T}}}{\bm{v}^{\mathrm{T}}\bm{v}} + \frac{4\bm{v}(\bm{v}^{\mathrm{T}}\bm{v})\bm{v}^{\mathrm{T}}}{(\bm{v}^{\mathrm{T}}\bm{v})^2} = I

なので直交行列である（鏡映を 2 回行うと元に戻る）。

次に、:math:`s = \sign(x_1)`、:math:`\bm{v} = \bm{x} + s\|\bm{x}\|\bm{e}_1` とする。:math:`sx_1 = |x_1|` を使うと

.. math::

   \begin{aligned}
   \bm{v}^{\mathrm{T}}\bm{x} &= \|\bm{x}\|^2 + \|\bm{x}\||x_1|, \\
   \bm{v}^{\mathrm{T}}\bm{v} &= \|\bm{x}\|^2 + 2\|\bm{x}\||x_1| + \|\bm{x}\|^2 = 2\bm{v}^{\mathrm{T}}\bm{x}
   \end{aligned}

となるので、:math:`H\bm{x} = \bm{x} - 2\bm{v}(\bm{v}^{\mathrm{T}}\bm{x})/(\bm{v}^{\mathrm{T}}\bm{v}) = \bm{x} - \bm{v} = -s\|\bm{x}\|\bm{e}_1` を得る。

符号を逆に選ぶと :math:`v_1 = x_1 - \|\bm{x}\|` となる。:math:`\bm{x} = (1, 10^{-9})` では、正確には :math:`\|\bm{x}\| = \sqrt{1 + 10^{-18}} \approx 1 + 5 \times 10^{-19}` だが、:math:`10^{-18}` は計算機イプシロンより小さいので、浮動小数点数では :math:`\|\bm{x}\|` がちょうど 1 になる。すると :math:`v_1 = 0`\ （正しくは約 :math:`-5 \times 10^{-19}`）となり、桁落ちで :math:`v_1` の情報が完全に失われる。実際に計算すると :math:`\bm{v} = (0, 10^{-9})` で、:math:`H\bm{x} = (1, -10^{-9})` となり、第 2 成分が消えずに符号が反転するだけである。:math:`\bm{v}` の小さな成分の相対誤差が、:math:`\bm{v}` の向き、つまり鏡の向きの大きな誤差になるためである。本文の符号の選び方では :math:`\bm{v} = (2, 10^{-9})` となり、:math:`H\bm{x} = (-1, 0)` が正しく得られる。

.. _ans-ch07-3:

**問 7.3**\ （:ref:`問題に戻る <ex-ch07-3>`）

密行列の QR 分解は 1 回 :math:`O(n^3)` で、シフト付き QR 法でも固有値 1 個あたり数回、合計で :math:`O(n)` 回の反復が必要なので、全体で :math:`O(n^4)` になる。最初に :math:`O(n^3)` の手間でヘッセンベルグ化しておけば、各反復は :math:`O(n^2)`\ （ギブンス回転で副対角成分を 1 つずつ消す）で済み、全体は :math:`O(n^3)` に下がる。対称行列では三重対角行列になり、各反復は :math:`O(n)`、反復全体で :math:`O(n^2)` となって、三重対角化の :math:`O(n^3)` が支配的になる。

ヘッセンベルグ形式が保たれることは次のように分かる。:math:`A_k` が上ヘッセンベルグ行列で :math:`R_k` が正則なら、:math:`Q_k = A_kR_k^{-1}` である。上三角行列の逆行列は上三角行列で、上ヘッセンベルグ行列に右から上三角行列をかけても上ヘッセンベルグ行列のままなので（第 :math:`j` 列は :math:`A_k` の第 1〜:math:`j` 列の 1 次結合になり、:math:`j + 1` 行目より下は 0）、:math:`Q_k` は上ヘッセンベルグ行列である。同様に、上三角行列 :math:`R_k` に左から上ヘッセンベルグ行列 :math:`Q_k` をかけた :math:`A_{k+1} = R_kQ_k` も上ヘッセンベルグ行列になる。:math:`A_k` が対称なら :math:`A_{k+1} = Q_k^{\mathrm{T}}A_kQ_k` も対称なので、対称かつ上ヘッセンベルグ、つまり三重対角行列が保たれる。

.. _ans-ch07-4:

**問 7.4**\ （:ref:`問題に戻る <ex-ch07-4>`）

右下の対角成分は 0 なので、シフトは :math:`\mu = 0` で、シフトなしの QR 法と同じになる。:math:`B` は直交行列なので、QR 分解は :math:`Q = B`、:math:`R = I` で与えられる（ハウスホルダー変換の符号の選び方によっては :math:`Q` と :math:`R` の対応する列と行の符号が反転するが、結論は同じ）。すると :math:`RQ = B` で、行列は変化しない。収束率の観点では、:math:`B` の固有値 :math:`\pm 1` がシフト 0 から等距離にあるので、収束率 :math:`|\lambda_n - \mu|/|\lambda_{n-1} - \mu|` がちょうど 1 になり、どちらの固有値にも近づけない。べき乗法が :math:`|\lambda_1| = |\lambda_2|` で収束しないのと同じ状況である。

ウィルキンソンのシフトは、右下の :math:`2 \times 2` 部分行列の固有値を使う。この例では部分行列が :math:`B` そのものなので、シフトは厳密な固有値 :math:`\mu = -1`\ （:math:`a = c` で同点のときはサンプルの約束で一方を選ぶ）になる。:math:`B - \mu I` は特異なので、QR 分解の :math:`R` の右下の成分が 0 になり、:math:`RQ` の最後の行が 0 になる。:math:`\mu I` を加えた :math:`A_1` の最後の行は :math:`(0, \mu)` で、副対角成分が 0、右下の成分が固有値 :math:`-1` となり、1 回で減次できる。実行結果（本文の ``qr_algorithm.py``）の最後の 3 行で、ウィルキンソンのシフトが 1 回の反復で固有値 :math:`\pm 1` を求めていることを確かめられる。固有値が対称に並んでいるような「同点」の状況でも、ウィルキンソンのシフトは片方の固有値に寄ったシフトを選ぶので、収束が保証される。

.. _ans-ch07-5:

**問 7.5**\ （:ref:`問題に戻る <ex-ch07-5>`）

固有値 10, 9, 5, 3, 2, 1 の対称行列 :math:`S` の固有ベクトル :math:`\bm{v}_1` に、:math:`\bm{v}_1` と直交する単位ベクトル :math:`\bm{d}` の :math:`\varepsilon` 倍を加えてレイリー商を計算した。非対称行列としては、:math:`S` に乱数の狭義上三角行列を加えた :math:`N` を使い、その実固有値の 1 つと右固有ベクトル :math:`\bm{w}` で同じ実験をした。

.. literalinclude:: ../examples/exercises/ex07_5_rayleigh_quotient_error.py
   :language: python
   :pyobject: main
   :linenos:
   :caption: ex07_5_rayleigh_quotient_error.py（レイリー商の誤差）

:download:`ex07_5_rayleigh_quotient_error.py をダウンロード <../examples/exercises/ex07_5_rayleigh_quotient_error.py>`

.. literalinclude:: _generated/outputs/ex07_5_rayleigh_quotient_error.txt
   :language: text

対称行列では、:math:`\varepsilon` を 1/10 にすると誤差が 1/100 になり、:math:`|\rho - \lambda|/\varepsilon^2` は 6.181 に収束している。これは式 :eq:`eq-ch07-rq-error` の係数 :math:`\lambda_1 - \bm{d}^{\mathrm{T}}S\bm{d}` の値である。1 次の項が消えるのは、:math:`S` の対称性により :math:`\bm{v}_1^{\mathrm{T}}S\bm{d} = \lambda_1\bm{v}_1^{\mathrm{T}}\bm{d} = 0` となるためである。

非対称行列では、誤差は :math:`\varepsilon` に比例し（比は約 0.135 に収束）、:math:`\varepsilon = 10^{-5}` でも誤差は :math:`10^{-6}` 程度ある。非対称行列では、展開したときの 1 次の項 :math:`\varepsilon(\bm{w}^{\mathrm{T}}N\bm{d} + \bm{d}^{\mathrm{T}}N\bm{w})` が消えないためである（:math:`\bm{w}^{\mathrm{T}}N \ne \lambda\bm{w}^{\mathrm{T}}`、つまり右固有ベクトルが左固有ベクトルと一致しない）。このため、レイリー商反復は対称行列では 3 次収束するが、非対称行列では 2 次収束にとどまる。

.. _ans-ch07-6:

**問 7.6**\ （:ref:`問題に戻る <ex-ch07-6>`）

両端が自由な系では、各ばねが両端の質点に逆向きの力を及ぼすだけなので、剛性行列 :math:`K` の各行の和が 0 になる。

.. literalinclude:: ../examples/exercises/ex07_6_free_chain.py
   :language: python
   :pyobject: free_chain_matrices
   :linenos:
   :caption: ex07_6_free_chain.py（両端が自由なばね・質点系の行列）

:download:`ex07_6_free_chain.py をダウンロード <../examples/exercises/ex07_6_free_chain.py>`

.. literalinclude:: _generated/outputs/ex07_6_free_chain.txt
   :language: text

行の和が 0 なので :math:`K(1, 1, 1, 1)^{\mathrm{T}} = \bm{0}` であり、:math:`\omega^2 = 0` が固有値、:math:`(1, 1, 1, 1)` がその固有ベクトルになる。これは全体が同じだけずれる\ **剛体モード**\ （平行移動）で、ばねが伸び縮みしないので復元力が働かず、振動しない。計算された固有値は :math:`-2.4 \times 10^{-16}` と、丸め誤差のためわずかに負になっている。そのまま平方根をとると NaN になるので、サンプルでは負の値を 0 として :math:`\omega` を計算した。:math:`K` は特異で、条件数は :math:`10^{16}` 程度（計算機イプシロンの逆数程度）と表示される。この系では :math:`K\bm{x} = \bm{f}` を解いて静的な変位を求めることはできない（全体の位置が決まらない）が、固有値問題としては問題なく解ける。

ほかのモードは、``eigh`` が返す固有ベクトルが :math:`M` に関して直交するので、剛体モードとの間で :math:`\bm{1}^{\mathrm{T}}M\bm{v} = \sum_i m_iv_i = 0` を満たす（実行結果で 2〜4 番目が 0）。:math:`\sum_i m_iv_i` は重心の変位に質量の合計をかけたものなので、振動するモードはどれも\ **重心を動かさない**。外力が無ければ運動量が保存されることと対応している。
