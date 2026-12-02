.. _ch11:

数値積分
========

定積分 :math:`I = \int_a^b f(x)\,dx` を、有限個の点での関数値の重み付きの和

.. math::
   :label: eq-ch11-quadrature

   I \approx Q_n = \sum_{i=1}^{n} w_i f(x_i)

で近似することを数値積分（numerical integration）または求積（quadrature）という。:math:`x_i` を\ **節点**\ （node）、:math:`w_i` を\ **重み**\ （weight）と呼ぶ。原始関数が初等関数で書けない積分（:math:`e^{-x^2}` など）や、関数が数値計算の結果としてしか得られない場合、データとしてしか与えられない場合に必要になる。

数値微分（:ref:`10 章 <ch10>`）と違い、数値積分は丸め誤差に強い。重みが正で和が区間の長さに等しければ、関数値の誤差は増幅されないからである。そのため数値積分の主な関心は、少ない関数の評価回数でどれだけ打ち切り誤差を小さくできるか、そして被積分関数が滑らかでない場合や区間が無限の場合にどう対処するか、にある。本章では、補間に基づく台形則・シンプソン則から始めて、その誤差の次数を導いて実験で確かめ、ロンバーグ積分、ガウス求積、適応型積分、特異点と無限区間の扱い（二重指数関数型積分）、多重積分と次元の呪いを順に扱い、最後に SciPy の ``scipy.integrate`` の使い方と注意点をまとめる。

.. _ch11-interp:

補間に基づく積分公式
--------------------

式 :eq:`eq-ch11-quadrature` の重みを決める自然な方法は、被積分関数 :math:`f` を節点で補間する多項式 :math:`p` を作り、:math:`p` を厳密に積分することである。:ref:`8 章 <ch08>`\ のラグランジュ補間 :math:`p(x) = \sum_i f(x_i) L_i(x)` を積分すると

.. math::
   :label: eq-ch11-interp-weights

   \int_a^b p(x)\,dx = \sum_{i=1}^{n} f(x_i) \int_a^b L_i(x)\,dx, \qquad w_i = \int_a^b L_i(x)\,dx

となり、重みは基底多項式 :math:`L_i` の積分として決まる。このように作った公式を\ **補間型の求積公式**\ という。節点が :math:`n` 個なら補間多項式は :math:`n-1` 次以下なので、:math:`n-1` 次以下の多項式を厳密に積分できる。公式が厳密に積分できる多項式の最大の次数を、その公式の\ **精度の次数**\ （degree of exactness）という。

誤差は補間誤差の積分である。8 章の補間誤差の式

.. math::

   f(x) - p(x) = \frac{f^{(n)}(\xi(x))}{n!} \prod_{i=1}^{n} (x - x_i)

を積分すれば、積分公式の誤差が得られる。区間の長さを :math:`H = b - a` とすると、右辺の積は :math:`H^n` 程度、積分するとさらに :math:`H` が掛かるので、誤差は :math:`H^{n+1} f^{(n)}` 程度になる。ただし、節点を対称に配置した場合は打ち消し合いによって次数が 1 つ上がることがある。次の節のシンプソン則がその例である。

この結果から、精度を上げる方法が 2 つあることが分かる。1 つは区間を小区間に分けて :math:`H` を小さくし、各小区間に低次の公式を使う方法（複合公式、:numref:`ch11-composite`）。もう 1 つは節点を増やして多項式の次数を上げる方法である。後者は、節点を等間隔に置くと 8 章のルンゲ現象と同じ理由で失敗するが（:numref:`ch11-newton-cotes`）、節点を上手に選べば非常に効率がよい（:numref:`ch11-gauss`）。

.. _ch11-trap-simpson:

台形則とシンプソン則
--------------------

区間の両端 :math:`a, b` の 2 点で 1 次式の補間をして積分したものが\ **台形則**\ （trapezoidal rule）、両端と中点 :math:`m = (a+b)/2` の 3 点で 2 次式の補間をして積分したものが\ **シンプソン則**\ （Simpson's rule）である。中点 1 点で 0 次式（定数）を積分した\ **中点則**\ （midpoint rule）もよく使われる。

.. math::
   :label: eq-ch11-basic-rules

   \begin{aligned}
   T &= \frac{b-a}{2} \bigl( f(a) + f(b) \bigr) \\
   S &= \frac{b-a}{6} \bigl( f(a) + 4 f(m) + f(b) \bigr) \\
   M &= (b-a) f(m)
   \end{aligned}

:numref:`fig-ch11-rules` は、台形則とシンプソン則がどの面積で積分を近似しているかを示している。

.. figure:: _generated/images/fig_ch11_rules.svg
   :name: fig-ch11-rules
   :width: 100%

   台形則・シンプソン則・複合台形則が積分する面積（色を付けた部分）

誤差の導出
^^^^^^^^^^

誤差は、中点 :math:`m` のまわりのテイラー展開で求めるのが簡単である。半幅を :math:`\eta = (b-a)/2` とし、:math:`f(m + t) = f(m) + t f'(m) + \tfrac{t^2}{2} f''(m) + \tfrac{t^3}{6} f'''(m) + \tfrac{t^4}{24} f^{(4)}(m) + \cdots` を :math:`t \in [-\eta, \eta]` で積分すると、奇数次の項は対称性で消えて

.. math::

   I = 2\eta f(m) + \frac{\eta^3}{3} f''(m) + \frac{\eta^5}{60} f^{(4)}(m) + \cdots

となる。一方、:math:`f(a) + f(b) = 2 f(m) + \eta^2 f''(m) + \tfrac{\eta^4}{12} f^{(4)}(m) + \cdots` である。これらを式 :eq:`eq-ch11-basic-rules` と比べると、

.. math::
   :label: eq-ch11-basic-errors

   \begin{aligned}
   M - I &= -\frac{\eta^3}{3} f''(m) + O(\eta^5) = -\frac{(b-a)^3}{24} f''(m) + \cdots \\
   T - I &= \frac{2\eta^3}{3} f''(m) + O(\eta^5) = \frac{(b-a)^3}{12} f''(m) + \cdots \\
   S - I &= \frac{\eta^5}{90} f^{(4)}(m) + O(\eta^7) = \frac{(b-a)^5}{2880} f^{(4)}(m) + \cdots
   \end{aligned}

を得る。台形則と中点則の誤差は :math:`(b-a)^3 f''` に比例し、1 次式まで厳密である（精度の次数 1）。中点則の誤差は台形則の約半分で符号が逆であることも分かる。シンプソン則は 3 点の 2 次式の補間から作ったにもかかわらず、誤差は :math:`f^{(4)}` に比例し、3 次式まで厳密である（精度の次数 3）。これは、3 次の項 :math:`t^3` が対称な区間での積分でも、対称な節点での和でも 0 になるためである。なお、:math:`S = (2M + T)/3` が成り立つ。誤差の先頭の項が :math:`-1 : 2` の比なので、この組み合わせで :math:`f''` の項が消えるのである。

.. _ch11-composite:

複合公式と誤差の評価
--------------------

区間 :math:`[a, b]` を幅 :math:`h = (b-a)/n` の :math:`n` 個の小区間に分け、各小区間に台形則を適用して足し合わせたものが\ **複合台形則**\ （composite trapezoidal rule）である。隣り合う小区間で端点の値を共有するので、

.. math::
   :label: eq-ch11-composite-trap

   T_n = h \left( \frac{f(x_0)}{2} + f(x_1) + \cdots + f(x_{n-1}) + \frac{f(x_n)}{2} \right), \qquad x_i = a + ih

となる。:math:`n` を偶数として、隣り合う 2 つの小区間ごとにシンプソン則を適用したものが\ **複合シンプソン則**\ である。

.. math::
   :label: eq-ch11-composite-simpson

   S_n = \frac{h}{3} \bigl( f(x_0) + 4 f(x_1) + 2 f(x_2) + 4 f(x_3) + \cdots + 2 f(x_{n-2}) + 4 f(x_{n-1}) + f(x_n) \bigr)

各小区間の誤差は式 :eq:`eq-ch11-basic-errors` で :math:`b - a` を :math:`h`\ （シンプソン則では :math:`2h`）に置き換えたものであり、小区間の数は :math:`n = (b-a)/h` に比例する。誤差を足し合わせると、:math:`h` の次数が 1 つ下がる。

.. math::
   :label: eq-ch11-composite-errors

   T_n - I \approx \frac{(b-a) h^2}{12} \overline{f''}, \qquad S_n - I \approx \frac{(b-a) h^4}{180} \overline{f^{(4)}}

:math:`\overline{f''}` などは区間での平均的な値である（平均値の定理により、区間内のある点 :math:`\xi` での値 :math:`f''(\xi)` と書ける）。複合台形則は :math:`O(h^2)`、複合シンプソン則は :math:`O(h^4)` の公式である。

.. literalinclude:: ../examples/ch11_integration/newton_cotes.py
   :language: python
   :pyobject: trapezoid
   :linenos:
   :caption: newton_cotes.py（複合台形則）

.. literalinclude:: ../examples/ch11_integration/newton_cotes.py
   :language: python
   :pyobject: simpson
   :linenos:
   :caption: newton_cotes.py（複合シンプソン則）

:download:`newton_cotes.py をダウンロード <../examples/ch11_integration/newton_cotes.py>`

被積分関数 ``f`` は配列を受け取って配列を返す関数とし、NumPy で全節点の値をまとめて計算している。:math:`\int_0^1 e^x\,dx = e - 1` で誤差を調べた結果を示す。「次数」の列は、:math:`n` を 2 倍にしたときの誤差の比の :math:`\log_2` である。

.. literalinclude:: _generated/outputs/newton_cotes.txt
   :language: text
   :lines: 1-9

台形則・中点則の次数は 2、シンプソン則の次数は 4 であり、中点則の誤差は台形則のほぼ半分である。いずれも式 :eq:`eq-ch11-composite-errors` のとおりである。:numref:`fig-ch11-composite-error` に両対数グラフを示す。シンプソン則は :math:`n \approx 2000` で誤差が :math:`10^{-16}` 程度に達し、それ以上 :math:`n` を増やしても誤差はほぼ減らない。これは丸め誤差の限界であり、数値微分と違って :math:`n` を増やしても丸め誤差が急に増えることはない（関数値の誤差は重みの和 :math:`b-a` 倍以上には増幅されない）。

.. figure:: _generated/images/fig_ch11_composite_error.svg
   :name: fig-ch11-composite-error
   :width: 85%

   複合台形則・中点則・シンプソン則の誤差（:math:`\int_0^1 e^x\,dx`）

ここで導いた次数は、:math:`f` が十分に滑らか（台形則なら :math:`f''`、シンプソン則なら :math:`f^{(4)}` が有界）な場合の結果である。:math:`\sqrt{x}` のように端点で導関数が発散する関数では、どちらの公式も次数が下がる（問 11.4）。逆に、次の項で見るように、次数が理論より大幅に高くなる場合もある。

周期関数に対する台形則
^^^^^^^^^^^^^^^^^^^^^^

台形則の誤差を、:math:`h^2` の項だけでなくすべての項まで書いたものが\ **オイラー・マクローリンの公式**\ （Euler–Maclaurin formula）である。

.. math::
   :label: eq-ch11-euler-maclaurin

   \begin{aligned}
   T_n - I &= \frac{h^2}{12} \bigl( f'(b) - f'(a) \bigr) - \frac{h^4}{720} \bigl( f'''(b) - f'''(a) \bigr) \\
   &\quad + \cdots + c_{k} h^{2k} \bigl( f^{(2k-1)}(b) - f^{(2k-1)}(a) \bigr) + \cdots
   \end{aligned}

:math:`c_k = B_{2k}/(2k)!`\ （:math:`B_{2k}` はベルヌーイ数）であり、この級数は一般には収束しない漸近展開である。重要なのは、誤差が :math:`h` の偶数乗だけで書け、各項の係数が\ **端点での奇数階の導関数の差**\ だけで決まることである。

:math:`f` が周期 :math:`b - a` の滑らかな周期関数で、1 周期にわたって積分する場合は、:math:`f^{(2k-1)}(b) = f^{(2k-1)}(a)` がすべての :math:`k` で成り立つので、式 :eq:`eq-ch11-euler-maclaurin` の右辺の項はすべて 0 になる。これは誤差が :math:`h` のどんなべきよりも速く減ることを意味する。実際、:math:`f` が実軸を含む帯状の領域 :math:`|\operatorname{Im} z| < \alpha` で解析的なら、誤差は :math:`O(e^{-\alpha n})` と\ **指数関数的**\ に減る。

.. literalinclude:: ../examples/ch11_integration/periodic_trapezoid.py
   :language: python
   :pyobject: periodic_trapezoid
   :linenos:
   :caption: periodic_trapezoid.py（周期関数の台形則）

:download:`periodic_trapezoid.py をダウンロード <../examples/ch11_integration/periodic_trapezoid.py>`

:math:`e^{\cos x}`\ （積分値 :math:`2\pi I_0(1)`、:math:`I_0` は変形ベッセル関数）と :math:`1/(a + \cos x)`\ （積分値 :math:`2\pi/\sqrt{a^2 - 1}`）を :math:`[0, 2\pi]` で積分した結果を、周期的でない :math:`\int_0^1 e^x\,dx` と比べる。

.. literalinclude:: _generated/outputs/periodic_trapezoid.txt
   :language: text

:math:`e^{\cos x}` は 16 点で誤差が丸め誤差の水準に達しており、周期的でない場合の :math:`O(h^2)` とは比べものにならない（:numref:`fig-ch11-periodic`）。:math:`1/(a + \cos x)` は複素平面の :math:`\operatorname{Im} z = \pm \operatorname{arccosh} a` に特異点を持つので、収束の速さは :math:`e^{-n \operatorname{arccosh} a}` で決まる。:math:`a = 1.1` では特異点が実軸に近く（:math:`\operatorname{arccosh} 1.1 \approx 0.44`）、収束は指数関数的ではあるが遅い。この関数では誤差を厳密に計算でき、:math:`2 I r^n/(1 - r^n)`\ （:math:`r = e^{-\operatorname{arccosh} a}`、:math:`I` は積分値）が実験値と一致する。

.. figure:: _generated/images/fig_ch11_periodic.svg
   :name: fig-ch11-periodic
   :width: 85%

   周期関数の 1 周期の積分に対する台形則の誤差（片対数グラフ）。周期的でない場合（灰色）は :math:`O(h^2)` でしか減らない

この性質は、フーリエ係数の計算（離散フーリエ変換は周期関数の台形則そのものである）や、円周上の積分、無限区間で急速に減衰する関数の積分で活用される。「高次の公式ほど精度がよい」とは限らず、問題の構造に合った公式がもっともよいという例である。

.. _ch11-newton-cotes:

ニュートン・コーツ公式とその限界
--------------------------------

等間隔の節点 :math:`x_j = a + j(b-a)/m`\ （:math:`j = 0, \ldots, m`）での補間型の公式を、**ニュートン・コーツ公式**\ （Newton–Cotes formula）という。両端を含むものを閉じた公式、含まないものを開いた公式という。台形則（:math:`m = 1`）とシンプソン則（:math:`m = 2`）は閉じたニュートン・コーツ公式であり、中点則は開いた公式の最も簡単なものである。

重みは式 :eq:`eq-ch11-interp-weights` から求めてもよいが、「:math:`x^k`\ （:math:`k = 0, \ldots, m`）を厳密に積分する」という条件 :math:`\sum_j w_j x_j^k = \int_0^1 x^k\,dx = 1/(k+1)` を連立一次方程式として解くほうが簡単である。10 章の未定係数法と同じ考え方である。

.. literalinclude:: ../examples/ch11_integration/newton_cotes.py
   :language: python
   :pyobject: newton_cotes_weights
   :linenos:
   :caption: newton_cotes.py（ニュートン・コーツ公式の重み）

求めた重みと、重みの絶対値の和を示す。

.. literalinclude:: _generated/outputs/newton_cotes.txt
   :language: text
   :lines: 11-33

:math:`m = 8` で初めて負の重みが現れ、:math:`m \ge 10` ではすべての次数で負の重みが現れる（:numref:`fig-ch11-nc-weights`）。重みの和は常に 1（区間の長さ）なので、負の重みがあると絶対値の和 :math:`\sum_j |w_j|` が 1 を超え、:math:`m` とともに急速に大きくなる。

.. figure:: _generated/images/fig_ch11_nc_weights.svg
   :name: fig-ch11-nc-weights
   :width: 100%

   閉じたニュートン・コーツ公式の重み（左）と重みの絶対値の和（右）

負の重みが問題になる理由は 2 つある。第 1 に、関数値の誤差（丸め誤差や測定誤差）が :math:`\sum_j |w_j|` 倍まで増幅されうる。正の重みなら関数値の誤差がどれほどあっても積分値の誤差は区間の長さ倍に収まるが、負の重みがあると、大きな正負の項の打ち消し合いによる桁落ちが起きる。第 2 に、より本質的な問題として、等間隔の補間多項式は次数を上げても関数に収束するとは限らない（8 章のルンゲ現象）。補間が収束しなければ、その積分である公式も収束しない。:math:`1/(1 + 25x^2)` を :math:`[-1, 1]` で積分した結果を見ると、

.. literalinclude:: _generated/outputs/newton_cotes.txt
   :language: text
   :lines: 35-

同じ :math:`m + 1` 個の点を使うのに、1 つの高次のニュートン・コーツ公式は :math:`m` を増やすと誤差がかえって増え、複合台形則は着実に誤差が減っている。この結果から、等間隔の点で精度を上げたいときは公式の次数を上げずに複合公式を使う、というのが原則になる。次数の高い公式を使いたいなら、節点の位置を変える必要がある。それがガウス求積である。SciPy の ``scipy.integrate.newton_cotes`` も重みを返すが（上の出力で差 :math:`5.5 \times 10^{-13}` は、バンデルモンド行列を解く際の丸め誤差である）、実用で高次のものを使うことはほとんどない。

.. _ch11-romberg:

ロンバーグ積分
--------------

オイラー・マクローリンの公式（式 :eq:`eq-ch11-euler-maclaurin`）は、滑らかな関数に対する複合台形則の誤差が

.. math::

   T(h) = I + c_1 h^2 + c_2 h^4 + c_3 h^6 + \cdots

という :math:`h` の偶数乗の級数になることを示している。係数 :math:`c_k` は :math:`h` によらない。これは 10 章の中心差分とまったく同じ形であり、リチャードソン補外（:numref:`ch10-richardson`）で :math:`h^2, h^4, \ldots` の項を順に消すことができる。台形則に補外を繰り返し適用する方法を\ **ロンバーグ積分**\ （Romberg integration）という。:math:`R_{i,0} = T(h_0/2^i)` とし、

.. math::
   :label: eq-ch11-romberg

   R_{i,j} = \frac{4^j R_{i,j-1} - R_{i-1,j-1}}{4^j - 1} \qquad (j = 1, \ldots, i)

で表を作ると、:math:`R_{i,j}` の誤差は :math:`O(h^{2j+2})` になる。:math:`R_{i,1}` は複合シンプソン則と一致する（:math:`(4T(h/2) - T(h))/3` を展開すると式 :eq:`eq-ch11-composite-simpson` になる）。刻み幅を半分にするときは、前の段の関数値をそのまま使い、新しく加わる中点だけで関数を評価すればよい（:math:`T(h/2) = T(h)/2 + (h/2) \sum f(\text{midpoints})`）。

.. literalinclude:: ../examples/ch11_integration/romberg.py
   :language: python
   :pyobject: romberg
   :linenos:
   :caption: romberg.py（ロンバーグ積分）

:download:`romberg.py をダウンロード <../examples/ch11_integration/romberg.py>`

.. literalinclude:: _generated/outputs/romberg.txt
   :language: text

:math:`\int_0^1 e^x\,dx` では、33 回の関数の評価で誤差が :math:`10^{-16}` 程度になった。複合シンプソン則（表の 2 列目）で同じ精度を得るには数千回の評価が必要である。一方、:math:`\int_0^1 \sqrt{x}\,dx` では補外がほとんど効いていない。:math:`\sqrt{x}` は :math:`x = 0` で導関数が発散するので、式 :eq:`eq-ch11-euler-maclaurin` の前提が成り立たず、誤差は :math:`h^{1.5}` などの非整数のべきを含む形になる。補外が仮定する誤差の形と実際の誤差の形が違えば、補外は効かない。ロンバーグ積分は、滑らかな関数に対しては簡単で強力だが、被積分関数の滑らかさに強く依存する方法である。なお、SciPy にあった ``scipy.integrate.romberg`` は SciPy 1.15 で削除されたので、必要なら上のように自分で書くか、``quad`` を使う。

.. _ch11-gauss:

ガウス求積
----------

ニュートン・コーツ公式では節点を等間隔に固定し、重みだけを選んだ。:math:`n` 個の重みを自由に選べるので、:math:`n-1` 次まで厳密にできる。節点の位置も自由に選べば、自由度は :math:`2n` 個になり、:math:`2n - 1` 次までの多項式を厳密に積分できるはずである。この考えで作った公式が\ **ガウス求積**\ （Gaussian quadrature）である。区間 :math:`[-1, 1]` で重み関数が 1 の場合を\ **ガウス・ルジャンドル公式**\ （Gauss–Legendre quadrature）という。

節点はルジャンドル多項式の根
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

:ref:`9 章 <ch09>`\ で見たように、ルジャンドル多項式 :math:`P_n` は :math:`[-1, 1]` で互いに直交する多項式であり、:math:`P_n` は :math:`n-1` 次以下のすべての多項式と直交する。:math:`P_n` は :math:`(-1, 1)` に :math:`n` 個の相異なる実根を持つ。この根を節点 :math:`x_1, \ldots, x_n` とし、重みを補間型（式 :eq:`eq-ch11-interp-weights`）で決めた公式が、:math:`2n - 1` 次まで厳密であることを示そう。

:math:`2n - 1` 次以下の多項式 :math:`p` を :math:`P_n` で割り、:math:`p = q P_n + r`\ （:math:`q` と :math:`r` は :math:`n - 1` 次以下）と書く。積分は

.. math::

   \int_{-1}^{1} p(x)\,dx = \int_{-1}^{1} q(x) P_n(x)\,dx + \int_{-1}^{1} r(x)\,dx = \int_{-1}^{1} r(x)\,dx

である（第 1 項は直交性により 0）。一方、節点では :math:`P_n(x_i) = 0` なので :math:`p(x_i) = r(x_i)` であり、

.. math::

   \sum_{i=1}^{n} w_i p(x_i) = \sum_{i=1}^{n} w_i r(x_i) = \int_{-1}^{1} r(x)\,dx

となる（:math:`n` 点の補間型の公式は :math:`n - 1` 次以下の :math:`r` を厳密に積分する）。したがって両者は等しい。:math:`p = P_n^2`\ （:math:`2n` 次）では左辺が正、右辺が 0 になるので、:math:`2n - 1` 次が最大である。また、:math:`p = L_i^2`\ （:math:`2n - 2` 次）に適用すると :math:`w_i = \int L_i^2\,dx > 0` が得られ、**重みはすべて正**\ である。ニュートン・コーツ公式の弱点だった負の重みは現れない。滑らかな :math:`f` に対する :math:`n` 点の公式の誤差は

.. math::
   :label: eq-ch11-gauss-error

   I - Q_n = \frac{2^{2n+1} (n!)^4}{(2n+1) \bigl( (2n)! \bigr)^3} f^{(2n)}(\xi)

であり、係数は :math:`n` とともに非常に速く小さくなる。

節点と重みの計算
^^^^^^^^^^^^^^^^

NumPy の ``numpy.polynomial.legendre.leggauss(n)`` は、:math:`[-1, 1]` での :math:`n` 点の節点と重みを返す。一般の区間 :math:`[a, b]` には、1 次変換 :math:`x = \tfrac{b-a}{2} t + \tfrac{a+b}{2}` で写し、重みに :math:`(b-a)/2` を掛けて使う。

.. literalinclude:: ../examples/ch11_integration/gauss_legendre.py
   :language: python
   :pyobject: gauss_legendre
   :linenos:
   :caption: gauss_legendre.py（ガウス・ルジャンドル公式）

節点と重みは、直交多項式の 3 項漸化式から作る対称三重対角行列（ヤコビ行列）の固有値問題としても求められる。ルジャンドル多項式では非対角成分が :math:`\beta_k = k / \sqrt{4k^2 - 1}`\ （:math:`k = 1, \ldots, n-1`）、対角成分が 0 であり、固有値が節点、正規化した固有ベクトルの第 1 成分の 2 乗の 2 倍が重みになる。これを\ **ゴラブ・ウェルシュ法**\ （Golub–Welsch algorithm）という。:ref:`7 章 <ch07>`\ の対称行列の固有値計算（``numpy.linalg.eigh``）がそのまま使える。

.. literalinclude:: ../examples/ch11_integration/gauss_legendre.py
   :language: python
   :pyobject: golub_welsch
   :linenos:
   :caption: gauss_legendre.py（ゴラブ・ウェルシュ法）

:download:`gauss_legendre.py をダウンロード <../examples/ch11_integration/gauss_legendre.py>`

.. literalinclude:: _generated/outputs/gauss_legendre.txt
   :language: text

2 点の公式の節点は :math:`\pm 1/\sqrt{3} \approx \pm 0.577350`、3 点の公式の重みは :math:`5/9, 8/9, 5/9` である。``leggauss`` とゴラブ・ウェルシュ法の結果は丸め誤差の範囲で一致し、節点で :math:`P_n` がほぼ 0 になっている。3 点の公式は :math:`x^k` を :math:`k = 5` まで厳密に積分し、:math:`k = 6` で初めて誤差が出る（:math:`k = 7` で誤差が出ないのは、奇関数の積分が対称性で 0 になるためである）。:math:`e^x` は 6 点で誤差が丸め誤差の水準に達する。

:numref:`fig-ch11-gauss-nodes` に節点の配置を示す。節点は区間の両端に向かって密になり、チェビシェフ点（8 章）に似た分布をしている。等間隔の点の補間で問題になった区間の端での振動が、この分布によって抑えられる。

.. figure:: _generated/images/fig_ch11_gauss_nodes.svg
   :name: fig-ch11-gauss-nodes
   :width: 85%

   ガウス・ルジャンドル公式の節点（点の面積は重みに比例）

各手法の効率の比較
^^^^^^^^^^^^^^^^^^

:numref:`fig-ch11-method-compare` は、関数の評価回数と誤差の関係で各手法を比べたものである。:math:`e^x` のように複素平面全体で解析的な関数では、ガウス・ルジャンドル公式とロンバーグ積分が圧倒的に速く収束する。:math:`1/(1 + 25x^2)` は :math:`x = \pm i/5` に極を持つので、ガウス・ルジャンドル公式の収束は指数関数的だが遅くなり、40 点で誤差 :math:`10^{-7}` 程度である。それでも複合公式よりはるかに効率がよい。

.. figure:: _generated/images/fig_ch11_method_compare.svg
   :name: fig-ch11-method-compare
   :width: 100%

   関数の評価回数と誤差（左: :math:`e^x`、右: :math:`1/(1+25x^2)`）

ガウス求積の欠点は、:math:`n` を変えると節点がすべて変わり、前の計算の関数値を再利用できないことである。そこで、:math:`n` 点のガウス公式の節点に :math:`n + 1` 点を追加して精度を上げた\ **ガウス・クロンロッド公式**\ （Gauss–Kronrod quadrature）が考案された。2 つの公式の結果の差が誤差の推定値になる。SciPy の ``quad`` が内部で使う QUADPACK は、有限区間では 10 点のガウス公式と 21 点のクロンロッド公式の組を、無限区間では変数変換をしたうえで 7 点と 15 点の組を用いている。また、:math:`\int_0^\infty e^{-x} f(x)\,dx` にはガウス・ラゲール公式、:math:`\int_{-\infty}^{\infty} e^{-x^2} f(x)\,dx` にはガウス・エルミート公式のように、重み関数に合わせた直交多項式から作るガウス公式もある（``numpy.polynomial.laguerre.laggauss``、``numpy.polynomial.hermite.hermgauss``）。

.. _ch11-adaptive:

適応型積分
----------

被積分関数が区間の一部だけで急に変化する（ピーク、尖点、端点の特異性など）場合、一様な刻み幅の複合公式では、変化の激しい部分に合わせて全体を細かく分割することになり無駄が多い。必要な所だけを細かく分けるのが\ **適応型積分**\ （adaptive quadrature）である。

適応型積分の要素は、各小区間での誤差の推定と、推定が許容誤差を超える小区間の分割である。誤差の推定には、リチャードソン補外の式 :eq:`eq-ch10-richardson-est` が使える。区間 :math:`[a, b]` のシンプソン則を :math:`S`、2 等分した 2 つの小区間のシンプソン則の和を :math:`S_2` とすると、シンプソン則の誤差は :math:`h^4` に比例するので、

.. math::
   :label: eq-ch11-adaptive-est

   S_2 - I \approx \frac{S_2 - S}{2^4 - 1} = \frac{S_2 - S}{15}

である。:math:`|S_2 - S| \le 15\,\tau`\ （:math:`\tau` はその小区間の許容誤差）なら小区間を受け入れ、そうでなければさらに 2 等分して、それぞれに許容誤差 :math:`\tau/2` を配って同じことを繰り返す。受け入れるときは :math:`S_2 + (S_2 - S)/15` を返す。これはリチャードソン補外であり、精度が 1 段上がる。この手順は再帰で素直に書ける。

.. literalinclude:: ../examples/ch11_integration/adaptive_simpson.py
   :language: python
   :pyobject: adaptive_simpson
   :linenos:
   :caption: adaptive_simpson.py（適応型シンプソン積分）

:download:`adaptive_simpson.py をダウンロード <../examples/ch11_integration/adaptive_simpson.py>`

関数値は端点と中点で共有されるので、再帰の各段では新しい 2 点（左右の小区間の中点）だけを評価している。:math:`x = 0.3` で導関数が発散する :math:`\sqrt{|x - 0.3|}` で試した結果を示す。

.. literalinclude:: _generated/outputs/adaptive_simpson.txt
   :language: text

許容誤差 :math:`10^{-10}` を満たすのに、適応型は 1785 回の評価で済むが、一様な複合シンプソン則は 100 万回以上の評価を要する。尖点の近くでは複合シンプソン則の次数が下がるため、一様な分割は極めて非効率になる。:numref:`fig-ch11-adaptive` に、許容誤差 :math:`10^{-6}` で採用された小区間を示す。尖点の近くでは小区間の幅が :math:`10^{-8}` 程度まで小さくなり、関数が滑らかな部分では :math:`0.25` 程度の幅で済んでいる。

.. figure:: _generated/images/fig_ch11_adaptive.svg
   :name: fig-ch11-adaptive
   :width: 85%

   適応型シンプソン積分で採用された小区間（上: 端点の位置、下: 小区間の中心と幅）

適応型積分にも弱点がある。誤差の推定は関数を評価した点の情報だけに基づくので、最初の数点がすべて細いピークを外すと、誤差の推定が 0 になり、すぐに停止して誤った値を返す。上の出力の最後の行がその例で、幅 0.001 のガウス型のピークを 5 回の評価で「積分値 0」と判定している。また、許容誤差を小さくしすぎると、丸め誤差のために :math:`|S_2 - S|` がいつまでも小さくならず、分割が際限なく続くことがある。そのため実装には再帰の深さの上限（上の ``max_depth``）が必要であり、上限に達したら利用者に知らせるべきである。SciPy の ``quad`` が出す警告は、まさにこの状況を知らせるものである（:numref:`ch11-scipy`）。

.. _ch11-singular:

特異点・無限区間・振動する被積分関数
------------------------------------

変数変換で特異性を取り除く
^^^^^^^^^^^^^^^^^^^^^^^^^^

端点で被積分関数が発散する積分（:math:`\int_0^1 x^{-1/2}\,dx` など）や、導関数が発散する積分では、これまでの公式の誤差評価の前提が崩れる。端点で関数を評価しないガウス公式や中点則なら計算はできるが、収束は遅い。有効な対処は、変数変換で特異性を弱めることである。例えば :math:`x = t^2` とおくと

.. math::

   \int_0^1 \frac{g(x)}{\sqrt{x}}\,dx = \int_0^1 \frac{g(t^2)}{t} \, 2t\,dt = 2 \int_0^1 g(t^2)\,dt

となり、:math:`g` が滑らかなら特異性は完全に消える。ただし、この方法は特異性の形（:math:`x^{-1/2}`）を知っている必要がある。

無限区間 :math:`[0, \infty)` は、:math:`x = t/(1-t)` などの変換で有限区間 :math:`[0, 1)` に写せる（:math:`dx = dt/(1-t)^2`）。変換後の被積分関数が :math:`t \to 1` でどう振る舞うかは元の関数の減衰の速さで決まるので、変換後の関数が端点で特異になる場合もある。区間を有限の値で打ち切る方法もあるが、打ち切りの誤差を見積もる必要がある。

二重指数関数型積分
^^^^^^^^^^^^^^^^^^

端点の特異性の形を知らなくても使える強力な方法が、高橋秀俊と森正武が提案した\ **二重指数関数型積分**\ （double exponential formula、DE 公式）である。:math:`[-1, 1]` の積分に対して、変数変換

.. math::
   :label: eq-ch11-tanh-sinh

   x = \tanh\left( \frac{\pi}{2} \sinh t \right), \qquad \frac{dx}{dt} = \frac{\frac{\pi}{2} \cosh t}{\cosh^2\left( \frac{\pi}{2} \sinh t \right)}

を施し、:math:`t \in (-\infty, \infty)` の積分を刻み幅 :math:`h` の台形則で計算する。この変換は **tanh-sinh 変換**\ とも呼ばれる。:math:`t \to \pm \infty` で :math:`dx/dt` は :math:`\exp(-\tfrac{\pi}{2} e^{|t|})` のように\ **二重指数関数的**\ に減衰する。端点の特異性が :math:`(1 - x)^{-1/2}` のように代数的であれば、それに掛かる :math:`dx/dt` の減衰がはるかに速いので、変換後の被積分関数は両端で二重指数関数的に 0 に近づく（:numref:`fig-ch11-tanh-sinh` の左）。無限区間で急速に減衰する滑らかな関数には、台形則が非常に高い精度を持つ（周期関数の場合と同じく、オイラー・マクローリンの公式の端点の項が実質的に消える）。その結果、誤差は評価点数 :math:`N` に対して :math:`O(\exp(-cN/\log N))` 程度で減る。

実装では、:math:`t` を有限の範囲 :math:`[-t_{\max}, t_{\max}]` で打ち切る。区間 :math:`[0, 1]` に写した形 :math:`x = 1/(1 + e^{-\pi \sinh t})` で計算すると、:math:`x` が 0 に近い節点も相対精度よく表現できる。一方、1 に近い節点は丸めで 1 と一致してしまうので除く（その重みは無視できるほど小さい）。この丸めのため、特異点は左端 :math:`x = 0` に来るように変数を選ぶのが安全である。

.. literalinclude:: ../examples/ch11_integration/improper_integrals.py
   :language: python
   :pyobject: tanh_sinh_points
   :linenos:
   :caption: improper_integrals.py（tanh-sinh 公式の節点と重み）

.. literalinclude:: ../examples/ch11_integration/improper_integrals.py
   :language: python
   :pyobject: tanh_sinh
   :linenos:
   :caption: improper_integrals.py（tanh-sinh 公式）

:download:`improper_integrals.py をダウンロード <../examples/ch11_integration/improper_integrals.py>`

:math:`\int_0^1 x^{-1/2}\,dx = 2` と :math:`\int_0^1 \log x\,dx = -1` を、同じ点数のガウス・ルジャンドル公式と比べた結果と、無限区間の積分を :math:`x = t/(1-t)` で変換して計算した結果を示す。

.. literalinclude:: _generated/outputs/improper_integrals.txt
   :language: text

tanh-sinh 公式は、刻み幅 :math:`h` を半分にするたびに正しい桁数がほぼ倍になり、29 点で :math:`10^{-13}` 以下の誤差に達する。ガウス・ルジャンドル公式は、点数を 2 倍にしても誤差が :math:`1/2`\ （:math:`x^{-1/2}`）や :math:`1/4`\ （:math:`\log x`）にしかならない。ガウス公式の高い精度は被積分関数が滑らかなことを前提にしており、端点の特異性には弱い。:numref:`fig-ch11-tanh-sinh` にこの比較を示す。無限区間の例では、変換後の関数の特異点が複素平面で実軸の近くにあるため、有限区間の例より収束が遅い。無限区間用には :math:`x = \exp(\tfrac{\pi}{2} \sinh t)` などの別の二重指数関数型の変換が用意されている。SciPy 1.15 以降には ``scipy.integrate.tanhsinh`` がある（:numref:`ch11-scipy`）。

.. figure:: _generated/images/fig_ch11_tanh_sinh.svg
   :name: fig-ch11-tanh-sinh
   :width: 100%

   tanh-sinh 変換後の被積分関数（左）と、端点に特異性を持つ積分の誤差（右）

振動する被積分関数
^^^^^^^^^^^^^^^^^^

:math:`\int_0^\infty \cos(\omega x) g(x)\,dx` のように激しく振動する被積分関数では、正と負の部分が大きく打ち消し合うため、1 周期あたり数点以上の節点が必要になり、通常の公式は効率が悪い。振動の因子 :math:`\cos \omega x` や :math:`\sin \omega x` を重み関数として扱い、残りの滑らかな部分 :math:`g` だけを近似する公式（フィロン型の公式、QUADPACK の QAWO・QAWF）が有効である。SciPy の ``quad`` では ``weight="cos"`` または ``"sin"`` と ``wvar=ω`` で指定する。また、:math:`\int_0^1 \sin(1/x)\,dx` のように端点の近くで無限に振動する積分は、:math:`u = 1/x` の変換で無限区間の振動積分 :math:`\int_1^\infty \sin(u)/u^2\,du` に直すとよい（次の節の例 [4]）。

.. _ch11-multiple:

多重積分と次元の呪い
--------------------

2 重積分 :math:`\int_0^1 \int_0^1 f(x, y)\,dx\,dy` は、1 次元の公式を各軸に適用すれば計算できる。各軸に :math:`n` 点の公式（節点 :math:`x_i`、重み :math:`w_i`）を使うと、

.. math::
   :label: eq-ch11-tensor

   \int_{[0,1]^d} f(\bm{x})\,d\bm{x} \approx \sum_{i_1=1}^{n} \cdots \sum_{i_d=1}^{n} w_{i_1} \cdots w_{i_d}\, f(x_{i_1}, \ldots, x_{i_d})

となる。これを\ **テンソル積**\ の公式という。評価点の数は :math:`N = n^d` であり、次元 :math:`d` について指数関数的に増える。

.. literalinclude:: ../examples/ch11_integration/multiple_integrals.py
   :language: python
   :pyobject: tensor_rule
   :linenos:
   :caption: multiple_integrals.py（テンソル積の公式）

:download:`multiple_integrals.py をダウンロード <../examples/ch11_integration/multiple_integrals.py>`

1 次元で誤差 :math:`O(h^p)` の公式を使うと、:math:`h = 1/n = N^{-1/d}` なので、誤差は評価回数 :math:`N` に対して :math:`O(N^{-p/d})` で減る。次元が上がるほど、同じ評価回数で得られる精度が急速に悪くなる。これを\ **次元の呪い**\ （curse of dimensionality）という。:math:`\int_{[0,1]^d} e^{-|\bm{x}|^2}\,d\bm{x}` で試した結果を示す。

.. literalinclude:: _generated/outputs/multiple_integrals.txt
   :language: text

台形則で 1 次元の相対誤差 :math:`10^{-6}` を得るには 288 点が必要であり、同程度の精度を 6 次元で得るには :math:`5.7 \times 10^{14}` 回、10 次元では :math:`3.9 \times 10^{24}` 回の評価が必要になる。これは現実的ではない。各軸 4 点のガウス公式なら 5 次元でも 1024 回の評価で相対誤差 :math:`10^{-6}` 程度に達するが、10 次元では :math:`4^{10} \approx 10^6`、20 次元では :math:`4^{20} \approx 10^{12}` となり、やはり限界がある。:numref:`fig-ch11-curse` に、評価回数と誤差の関係を次元ごとに示す。傾きが :math:`-2/d` と緩やかになっていくことが分かる。

.. figure:: _generated/images/fig_ch11_curse.svg
   :name: fig-ch11-curse
   :width: 85%

   テンソル積の台形則の評価回数と相対誤差（次元 :math:`d = 1, 2, 3, 4`）

高次元の積分では、誤差が :math:`O(N^{-1/2})` で次元によらないモンテカルロ法や、それを改良した準モンテカルロ法が使われる。これらは :ref:`15 章 <ch15>`\ で扱う。数次元までの滑らかな積分なら、テンソル積のガウス公式や、``scipy.integrate.dblquad``・``tplquad``・``nquad``\ （1 次元の ``quad`` を入れ子にしたもの）、``scipy.integrate.cubature``\ （多次元の適応型積分）が使える。積分領域が長方形でない場合は、``dblquad`` のように内側の積分の範囲を外側の変数の関数として与えるか、変数変換で長方形に写す。

.. _ch11-scipy:

SciPy による積分
----------------

実務では ``scipy.integrate`` を使う。主な関数を\ :numref:`tab-ch11-scipy` にまとめる。

.. list-table:: scipy.integrate の主な積分関数
   :name: tab-ch11-scipy
   :header-rows: 1
   :widths: 30 70

   * - 関数
     - 用途
   * - ``quad``
     - 関数の 1 次元の積分。QUADPACK による適応型のガウス・クロンロッド公式。無限区間、端点の特異性、振動の重み、既知の特異点の指定（``points``）に対応する
   * - ``dblquad``・``tplquad``・``nquad``
     - 2 重・3 重・多重積分（``quad`` を入れ子にしたもの）
   * - ``tanhsinh``
     - 二重指数関数型（tanh-sinh）積分。配列を受け取る関数を渡し、多数の積分をまとめて計算できる
   * - ``fixed_quad``
     - 固定の :math:`n` 点のガウス・ルジャンドル公式
   * - ``cubature``
     - 多次元の長方形領域での適応型積分
   * - ``trapezoid``・``simpson``
     - 標本値（データ）の積分。それぞれ複合台形則と複合シンプソン則
   * - ``cumulative_trapezoid``・``cumulative_simpson``
     - 標本値の不定積分（累積の積分）

以前の版にあった ``trapz``・``simps``・``cumtrapz`` は ``trapezoid``・``simpson``・``cumulative_trapezoid`` に名前が変わり、古い名前と ``romberg``・``quadrature`` は SciPy 1.14〜1.15 で削除された。古い資料のコードを使うときは注意する。

quad の戻り値と警告
^^^^^^^^^^^^^^^^^^^

``quad(f, a, b)`` は ``(積分値, 誤差の推定値)`` の組を返す。誤差の推定値は、ガウス公式とクロンロッド公式の差などから求めた\ **推定**\ であり、保証ではない。``full_output=1`` を指定すると 3 番目の戻り値として評価回数（``neval``）、小区間の数（``last``）などを含む辞書が返る。区間の分割回数の上限（``limit``、既定は 50）に達するなど、要求精度を満たせなかった場合は ``IntegrationWarning`` を出す。この警告は無視してはならない。以下の例でいくつかの場面を確かめる。

.. literalinclude:: ../examples/ch11_integration/scipy_quad.py
   :language: python
   :pyobject: narrow_peak
   :linenos:
   :caption: scipy_quad.py（細いピークの見落としと points 引数）

.. literalinclude:: ../examples/ch11_integration/scipy_quad.py
   :language: python
   :pyobject: oscillatory
   :linenos:
   :caption: scipy_quad.py（警告の確認と振動の重み）

.. literalinclude:: ../examples/ch11_integration/scipy_quad.py
   :language: python
   :pyobject: double_integral
   :linenos:
   :caption: scipy_quad.py（dblquad による 2 重積分）

:download:`scipy_quad.py をダウンロード <../examples/ch11_integration/scipy_quad.py>`

.. literalinclude:: _generated/outputs/scipy_quad.txt
   :language: text

結果から次のことが読み取れる。

- [1] 滑らかな関数では、21 回の評価で丸め誤差の水準の精度が得られる。誤差の推定値（:math:`1.9 \times 10^{-14}`）は実際の誤差より大きめであり、通常は安全側の推定になっている。
- [2] 無限区間と、端点で発散する積分も計算できる。``quad`` は無限区間を変数変換で有限区間に写し、端点の特異性には補外（イプシロン・アルゴリズム）を併用している。
- [3] 長い区間の一部にだけ細いピークがある関数では、最初の評価点がすべてピークを外し、積分値 0、誤差の推定値 0 という\ **誤った結果を警告なしに**\ 返す。適応型積分の弱点（:numref:`ch11-adaptive`）がそのまま現れている。ピークの位置が分かっているなら、``points`` に指定してその近くで区間を分けると正しく計算できる。
- [4] :math:`\sin(1/x)` では分割の上限に達して ``IntegrationWarning`` が出て、結果の誤差は :math:`10^{-3}` 程度にとどまる。:math:`u = 1/x` の変換と ``weight="sin"`` を使うと :math:`10^{-11}` 程度まで改善する。
- [5] フーリエ型の積分も ``weight="cos"`` で精度よく計算できる。
- [6] ``dblquad(func, a, b, gfun, hfun)`` は :math:`\int_a^b \int_{g(x)}^{h(x)} \mathrm{func}(y, x)\,dy\,dx` を計算する。``func`` の引数の順序が ``(y, x)`` である点に注意する。
- [7] ``tanhsinh`` は結果をオブジェクトで返し、積分値は ``integral``、誤差の推定値は ``error``、評価回数は ``nfev`` で得られる。
- [8] データしか無い場合は ``trapezoid`` と ``simpson`` を使う。21 点の :math:`\sin x` で、シンプソン則は台形則より 3 桁精度がよい。

まとめると、``quad`` を使うときは、(1) 誤差の推定値と警告を必ず確認する、(2) 被積分関数の不連続点・ピーク・特異点の位置が分かっているなら ``points`` で教える、(3) 振動する関数には ``weight`` を使う、(4) 結果が疑わしいときは区間を分けたり変数変換をしたりして、別の方法で計算した値と比べる、ことが大切である。

まとめ
------

- 補間型の求積公式は、補間多項式を厳密に積分して重みを決める。台形則・中点則は 1 次式まで、シンプソン則は 3 次式まで厳密であり、複合公式の誤差はそれぞれ :math:`O(h^2)`、:math:`O(h^4)` である。
- オイラー・マクローリンの公式により、台形則の誤差は :math:`h` の偶数乗の級数で、係数は端点での奇数階の導関数で決まる。滑らかな周期関数の 1 周期の積分では、台形則は指数関数的に収束する。
- 等間隔の節点で次数を上げたニュートン・コーツ公式は、負の重みが現れて不安定になり、ルンゲ現象のために収束しない。精度を上げるには複合公式を使う。
- ロンバーグ積分は、台形則にリチャードソン補外を繰り返して高い次数を得る。被積分関数が滑らかでなければ効かない。
- :math:`n` 点のガウス・ルジャンドル公式は、ルジャンドル多項式の根を節点とし、:math:`2n - 1` 次まで厳密で、重みはすべて正である。滑らかな関数に対して非常に効率がよい。
- 適応型積分は、誤差の推定に基づいて必要な所だけを分割する。最初の評価点が関数の特徴を外すと誤った結果を返すことがある。
- 端点の特異性と無限区間には変数変換が有効であり、二重指数関数型（tanh-sinh）積分は特異性の形を知らなくても高い精度を与える。
- テンソル積の公式の評価回数は次元について指数関数的に増える（次元の呪い）。高次元の積分には 15 章のモンテカルロ法を使う。
- ``scipy.integrate.quad`` は誤差の推定値と警告を必ず確認し、特異点などの情報は ``points`` や ``weight`` で与える。

確認問題
--------

.. _ex-ch11-1:

**問 11.1**\ （計算・導出）シンプソン則 :math:`S = \tfrac{b-a}{6}(f(a) + 4f(m) + f(b))` が 3 次以下の多項式を厳密に積分することを、:math:`f(x) = 1, x, x^2, x^3` で確かめよ（区間を :math:`[-1, 1]` として計算してよい）。また :math:`f(x) = x^4` に対する誤差を求め、式 :eq:`eq-ch11-basic-errors` の係数 :math:`1/2880` と一致することを確かめよ。:ref:`→ 解答 <ans-ch11-1>`

.. _ex-ch11-2:

**問 11.2**\ （計算・導出）2 点の公式 :math:`\int_{-1}^{1} f(x)\,dx \approx w_1 f(x_1) + w_2 f(x_2)` が :math:`f = 1, x, x^2, x^3` を厳密に積分するように :math:`x_1, x_2, w_1, w_2` を決め、それが 2 点のガウス・ルジャンドル公式（節点は :math:`P_2(x) = (3x^2 - 1)/2` の根）と一致することを示せ。:ref:`→ 解答 <ans-ch11-2>`

.. _ex-ch11-3:

**問 11.3**\ （考察）ロンバーグ積分は :math:`\int_0^1 e^x\,dx` では 33 回の評価で丸め誤差の水準に達したが、:math:`\int_0^1 \sqrt{x}\,dx` では補外の効果がほとんど無かった。また、:math:`\int_0^{2\pi} e^{\cos x}\,dx` にロンバーグ積分を使うことには意味が無い。それぞれの理由を、オイラー・マクローリンの公式（式 :eq:`eq-ch11-euler-maclaurin`）を使って説明せよ。:ref:`→ 解答 <ans-ch11-3>`

.. _ex-ch11-4:

**問 11.4**\ （実装）\ :math:`\int_0^1 \sqrt{x}\,dx = 2/3` を複合台形則と複合シンプソン則で計算し、:math:`n` を増やしたときの誤差の次数を実験で求めよ。次数が理論値（2 と 4）より下がる理由を説明せよ。:ref:`→ 解答 <ans-ch11-4>`

.. _ex-ch11-5:

**問 11.5**\ （実装）2 重積分 :math:`\int_0^1 \int_0^1 e^{xy}\,dx\,dy` を、各軸 :math:`n` 点のガウス・ルジャンドル公式のテンソル積で計算し、:math:`n = 1, \ldots, 8` での誤差を調べよ。厳密値は :math:`\mathrm{Ei}(1) - \gamma`\ （:math:`\mathrm{Ei}` は指数積分、:math:`\gamma` はオイラーの定数）である。``scipy.integrate.dblquad`` の結果とも比べよ。:ref:`→ 解答 <ans-ch11-5>`
