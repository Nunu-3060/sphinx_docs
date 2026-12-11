付録 A 記号一覧
==================================================

本書と大学の数学書でよく使う記号をまとめる。記号の使い方は本や分野によって少しずつ異なるので、初めて読む本では冒頭の記号の説明を確かめるとよい。

論理
--------------------------------------------------

論理記号の意味と使い方は :doc:`ch03_language_and_proof` で詳しく扱う。

.. list-table:: 論理の記号
   :header-rows: 1
   :widths: 20 30 50

   * - 記号
     - 読み方
     - 意味
   * - :math:`\neg P`
     - 非 P、P でない
     - 否定。P が真のとき偽、偽のとき真。:math:`\overline{P}` とも書く
   * - :math:`P \land Q`
     - P かつ Q
     - 論理積。両方が真のときだけ真
   * - :math:`P \lor Q`
     - P または Q
     - 論理和。少なくとも一方が真のとき真
   * - :math:`P \Rightarrow Q`
     - P ならば Q
     - 含意。P が真で Q が偽のときだけ偽
   * - :math:`P \Leftrightarrow Q`
     - P と Q は同値
     - 両方とも真か、両方とも偽のとき真。「必要十分条件」
   * - :math:`\forall x`
     - 任意の x について、すべての x について
     - 全称量化子
   * - :math:`\exists x`
     - ある x が存在して
     - 存在量化子。:math:`\exists!\, x` は「ただ 1 つ存在する」
   * - :math:`:=`
     - 左辺を右辺で定義する
     - 定義。:math:`\stackrel{\mathrm{def}}{=}` とも書く
   * - :math:`\square`、:math:`\blacksquare`、Q.E.D.
     - 証明終わり
     - 証明の終わりを示す

集合と写像
--------------------------------------------------

.. list-table:: 集合と写像の記号
   :header-rows: 1
   :widths: 25 30 45

   * - 記号
     - 読み方
     - 意味
   * - :math:`a \in A`
     - a は A に属する
     - a が集合 A の要素である。:math:`a \notin A` はその否定
   * - :math:`A \subseteq B`
     - A は B の部分集合
     - A の要素はすべて B の要素である。本書ではこの記号を使う。:math:`A \subset B` と書く本も多いが、本によっては :math:`\subset` を真部分集合（A ≠ B のもの）の意味で使う
   * - :math:`\emptyset`
     - 空集合
     - 要素を 1 つも持たない集合
   * - :math:`A \cup B`、:math:`A \cap B`
     - A と B の和集合、共通部分
     - どちらかに属する要素の集合、両方に属する要素の集合
   * - :math:`A \setminus B`
     - A から B を除いた差集合
     - A に属し B に属さない要素の集合。:math:`A - B` とも書く
   * - :math:`A^c`
     - A の補集合
     - 全体集合のうち A に属さない要素の集合。:math:`\overline{A}` とも書く
   * - :math:`A \times B`
     - A と B の直積
     - :math:`a \in A` と :math:`b \in B` の組 :math:`(a, b)` 全体の集合
   * - :math:`2^A`、:math:`\mathcal{P}(A)`
     - A のべき集合
     - A の部分集合全体の集合
   * - :math:`\{x \in A \mid P(x)\}`
     - P(x) を満たす A の要素 x 全体
     - 条件による集合の書き方。縦線の代わりにコロンを使うこともある
   * - :math:`|A|`、:math:`\# A`
     - A の要素の個数
     - 有限集合の要素の個数。無限集合では濃度（:doc:`ch06_foundations`）
   * - :math:`f \colon A \to B`
     - A から B への写像 f
     - A を定義域、B を終域とする写像
   * - :math:`x \mapsto f(x)`
     - x を f(x) に写す
     - 写像による対応の書き方
   * - :math:`g \circ f`
     - g と f の合成
     - :math:`(g \circ f)(x) = g(f(x))`。f を先に施す
   * - :math:`f^{-1}`
     - f の逆写像
     - 全単射 f の逆の対応。集合 :math:`f^{-1}(C)` は逆像を表す
   * - :math:`\sim`、:math:`\equiv`
     - 同値、合同
     - 同値関係。:math:`a \equiv b \pmod{n}` は n を法とする合同（:doc:`ch09_number_theory`）

数の集合
--------------------------------------------------

数の体系は :doc:`ch05_number_systems` で扱う。本書では自然数 :math:`\mathbb{N}` を 0 を含まない :math:`\{1, 2, 3, \ldots\}` とする。0 を含める本もあるので注意する。

.. list-table:: 数の集合の記号
   :header-rows: 1
   :widths: 20 25 55

   * - 記号
     - 名前
     - 内容
   * - :math:`\mathbb{N}`
     - 自然数全体
     - :math:`\{1, 2, 3, \ldots\}`
   * - :math:`\mathbb{Z}`
     - 整数全体
     - :math:`\{\ldots, -2, -1, 0, 1, 2, \ldots\}`。ドイツ語の Zahlen（数）から
   * - :math:`\mathbb{Q}`
     - 有理数全体
     - 整数の比で表せる数。商（quotient）から
   * - :math:`\mathbb{R}`
     - 実数全体
     - 数直線上の点に対応する数
   * - :math:`\mathbb{C}`
     - 複素数全体
     - :math:`a + bi`\ （:math:`a, b \in \mathbb{R}`、:math:`i^2 = -1`）の形の数
   * - :math:`\mathbb{R}^n`
     - n 次元の実数空間
     - 実数の n 個の組全体。n 次元の数ベクトル空間
   * - :math:`\mathbb{Z}/n\mathbb{Z}`
     - n を法とする剰余類
     - 整数を n で割った余りで分類したもの（:doc:`ch08_algebra`、:doc:`ch09_number_theory`）
   * - :math:`\mathbb{F}_p`
     - p 個の要素を持つ有限体
     - p は素数。:math:`\mathbb{Z}/p\mathbb{Z}` と同じもの

解析
--------------------------------------------------

.. list-table:: 解析の記号
   :header-rows: 1
   :widths: 25 30 45

   * - 記号
     - 読み方
     - 意味
   * - :math:`\lim_{n \to \infty} a_n`
     - 数列の極限
     - n を限りなく大きくしたときに :math:`a_n` が近づく値（:doc:`ch12_calculus_and_real_analysis`）
   * - :math:`\sup A`、:math:`\inf A`
     - 上限、下限
     - A の上界のうち最小のもの、下界のうち最大のもの
   * - :math:`\max A`、:math:`\min A`
     - 最大値、最小値
     - A に属する最大・最小の要素。無限集合では存在しないことがある
   * - :math:`\frac{df}{dx}`、:math:`f'(x)`
     - f の導関数
     - 微分。:math:`\dot{x}` は時間についての微分を表すことが多い
   * - :math:`\frac{\partial f}{\partial x}`
     - f の x についての偏微分
     - 多変数関数で x 以外の変数を固定して微分する
   * - :math:`\nabla f`
     - ナブラ f、f の勾配
     - 偏微分を並べたベクトル。:math:`\operatorname{grad} f` とも書く
   * - :math:`\int_a^b f(x)\,dx`
     - f の a から b までの定積分
     - 積分
   * - :math:`\sum_{k=1}^{n} a_k`
     - :math:`a_1` から :math:`a_n` までの和
     - 総和
   * - :math:`\prod_{k=1}^{n} a_k`
     - :math:`a_1` から :math:`a_n` までの積
     - 総積
   * - :math:`n!`
     - n の階乗
     - :math:`1 \times 2 \times \cdots \times n`。:math:`0! = 1`
   * - :math:`\binom{n}{k}`
     - 二項係数
     - n 個から k 個を選ぶ組合せの数。高校の :math:`{}_n\mathrm{C}_k` と同じ（:doc:`ch16_discrete_mathematics`）
   * - :math:`O(g(n))`
     - オーダー g(n)
     - 大きな n で定数倍を除いて g(n) 以下で抑えられること（:doc:`ch19_computational_mathematics`）
   * - :math:`f(x) \sim g(x)`
     - f と g は漸近的に等しい
     - :math:`f(x)/g(x) \to 1`。文脈によって別の意味にも使う
   * - :math:`\|x\|`
     - x のノルム
     - ベクトルや関数の大きさ（:doc:`ch15_functional_and_fourier_analysis`）
   * - :math:`\langle x, y \rangle`
     - x と y の内積
     - :math:`x \cdot y` や :math:`(x, y)` とも書く

線形代数・確率
--------------------------------------------------

.. list-table:: 線形代数と確率の記号
   :header-rows: 1
   :widths: 25 30 45

   * - 記号
     - 読み方
     - 意味
   * - :math:`A^{\top}`
     - A の転置
     - 行と列を入れ替えた行列。:math:`{}^t\!A` とも書く
   * - :math:`A^{-1}`
     - A の逆行列
     - :math:`AA^{-1} = A^{-1}A = I` となる行列
   * - :math:`\det A`、:math:`|A|`
     - A の行列式
     - 線形変換による面積・体積の拡大率（符号付き）（:doc:`ch07_linear_algebra`）
   * - :math:`I`、:math:`E`
     - 単位行列
     - 対角成分が 1、それ以外が 0 の正方行列
   * - :math:`\dim V`
     - V の次元
     - ベクトル空間の基底の要素の個数
   * - :math:`P(A)`
     - 事象 A の確率
     - :math:`\Pr(A)` とも書く（:doc:`ch17_probability`）
   * - :math:`P(A \mid B)`
     - B のもとでの A の条件付き確率
     - :math:`P(A \cap B) / P(B)`
   * - :math:`E[X]`
     - X の期待値
     - 確率変数 X の平均。:math:`\mathbb{E}[X]` とも書く
   * - :math:`V[X]`
     - X の分散
     - :math:`E[(X - E[X])^2]`。:math:`\operatorname{Var}(X)` とも書く
   * - :math:`N(\mu, \sigma^2)`
     - 平均 μ、分散 σ² の正規分布
     - 2 つ目の引数は標準偏差ではなく分散であることに注意

ギリシア文字
--------------------------------------------------

数学では定数・変数・関数の名前にギリシア文字をよく使う。

.. list-table:: ギリシア文字
   :header-rows: 1
   :widths: 12 12 20 56

   * - 小文字
     - 大文字
     - 読み方
     - 数学でのよくある使い方
   * - :math:`\alpha`
     - :math:`A`
     - アルファ
     - 角度、定数、有意水準
   * - :math:`\beta`
     - :math:`B`
     - ベータ
     - 角度、係数、ベータ関数
   * - :math:`\gamma`
     - :math:`\Gamma`
     - ガンマ
     - 曲線、オイラー定数 γ、ガンマ関数 Γ
   * - :math:`\delta`
     - :math:`\Delta`
     - デルタ
     - 小さい正の数（ε-δ 論法）、変化量 Δx、デルタ関数、ラプラシアン Δ
   * - :math:`\epsilon`、:math:`\varepsilon`
     - :math:`E`
     - イプシロン
     - 小さい正の数（ε-δ 論法）、誤差
   * - :math:`\zeta`
     - :math:`Z`
     - ゼータ
     - ゼータ関数
   * - :math:`\eta`
     - :math:`H`
     - イータ
     - 効率、学習率
   * - :math:`\theta`
     - :math:`\Theta`
     - シータ
     - 角度、パラメーター、計算量の Θ 記法
   * - :math:`\iota`
     - :math:`I`
     - イオタ
     - 包含写像
   * - :math:`\kappa`
     - :math:`K`
     - カッパ
     - 曲率、条件数
   * - :math:`\lambda`
     - :math:`\Lambda`
     - ラムダ
     - 固有値、波長、λ 計算
   * - :math:`\mu`
     - :math:`M`
     - ミュー
     - 平均、測度
   * - :math:`\nu`
     - :math:`N`
     - ニュー
     - 振動数、測度
   * - :math:`\xi`
     - :math:`\Xi`
     - クサイ（グザイ）
     - 変数、確率変数
   * - :math:`o`
     - :math:`O`
     - オミクロン
     - ランダウの記号 O、o（ラテン文字として扱うことが多い）
   * - :math:`\pi`
     - :math:`\Pi`
     - パイ
     - 円周率、総積 Π、素数の個数 π(x)
   * - :math:`\rho`
     - :math:`P`
     - ロー
     - 密度、相関係数
   * - :math:`\sigma`
     - :math:`\Sigma`
     - シグマ
     - 標準偏差、置換、総和 Σ
   * - :math:`\tau`
     - :math:`T`
     - タウ
     - 時定数、置換
   * - :math:`\upsilon`
     - :math:`\Upsilon`
     - ウプシロン
     - あまり使われない
   * - :math:`\phi`、:math:`\varphi`
     - :math:`\Phi`
     - ファイ
     - 角度、写像、オイラー関数 φ(n)、標準正規分布の分布関数 Φ
   * - :math:`\chi`
     - :math:`X`
     - カイ
     - オイラー標数 χ、カイ二乗分布 χ²、特性関数
   * - :math:`\psi`
     - :math:`\Psi`
     - プサイ
     - 波動関数、写像
   * - :math:`\omega`
     - :math:`\Omega`
     - オメガ
     - 角振動数、1 の n 乗根、標本空間 Ω
