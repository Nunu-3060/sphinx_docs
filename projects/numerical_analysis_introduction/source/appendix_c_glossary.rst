.. _app-c:

付録 C 用語集
=============

本書で使う主な用語を、初めて詳しく説明した章ごとにまとめる。英語表記は、英語の文献や SciPy などのライブラリの文書を調べるときの手がかりになる。

1 章 はじめに
-------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 数値解析
     - numerical analysis
     - 数学の問題の答えを有限回の演算で近似的に求める方法を設計し、その近似の良さを解析する学問（1 章）
   * - 解析解
     - analytical solution
     - 既知の関数の有限個の組み合わせで書ける解（1 章）
   * - 数値解
     - numerical solution
     - 数の列として近似的に求めた解（1 章）
   * - オイラー法
     - Euler method
     - y\_{i+1} = y\_i + h f(y\_i) で時間を進める 1 次の方法（1 章で導入、12 章で詳述）
   * - 刻み幅
     - step size
     - 離散化の間隔 h（1 章）
   * - ホイン法
     - Heun's method
     - 2 次のルンゲ・クッタ法の一つ（1 章の問 1.3）
   * - モデル誤差
     - model error
     - 現象を数式で表すときの単純化による誤差（1 章、2 章）
   * - データの誤差
     - data error
     - 入力データ（測定値など）の不正確さによる誤差（2 章）

2 章 浮動小数点数と誤差
-----------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 浮動小数点数
     - floating-point number
     - 符号・仮数・指数の組で表した数（2 章）
   * - 仮数
     - significand (mantissa)
     - 浮動小数点数の有効数字の部分（2 章）
   * - 指数
     - exponent
     - 浮動小数点数の桁の位置を表す部分（2 章）
   * - IEEE 754
     - IEEE 754
     - 浮動小数点数の形式と演算を定める規格（2 章）
   * - 倍精度
     - double precision (binary64)
     - 64 ビットの浮動小数点数、p = 53（2 章）
   * - 単精度
     - single precision (binary32)
     - 32 ビットの浮動小数点数、p = 24（2 章）
   * - 非正規化数
     - subnormal number
     - 最小の正規化数より小さい数を仮数の先頭 0 で表す数（2 章）
   * - NaN
     - Not a Number
     - 定義できない演算の結果を表す特別な値（2 章）
   * - 計算機イプシロン
     - machine epsilon
     - 1 と 1 より大きい最小の浮動小数点数との差（倍精度で 2^-52）（2 章）
   * - 単位丸め誤差
     - unit roundoff
     - 丸めの相対誤差の上限 u = eps/2（2 章）
   * - 丸め
     - rounding
     - 実数を近い浮動小数点数で表すこと（既定は最近接偶数丸め）（2 章）
   * - 丸め誤差
     - rounding error
     - 有限桁の数で表し演算ごとに丸めることによる誤差（2 章）
   * - 打ち切り誤差
     - truncation error
     - 無限の操作を有限で打ち切ることによる誤差（2 章）
   * - 絶対誤差・相対誤差
     - absolute / relative error
     - \|x̂ − x\|と\|x̂ − x\|/\|x\|（2 章）
   * - 有効桁数
     - significant digits
     - 正しい 10 進の桁数、約 −log10(相対誤差)（2 章）
   * - 桁落ち
     - cancellation
     - 誤差を含むほぼ等しい数の引き算で有効桁が失われる現象（2 章）
   * - 情報落ち
     - absorption (loss of trailing digits)
     - 大きさの大きく異なる数の足し算で小さい数の下位の桁が失われる現象（2 章）
   * - ステルベンツの補題
     - Sterbenz lemma
     - y/2 ≤ x ≤ 2y なら x − y は正確に計算できるという性質（2 章）
   * - 標準モデル（浮動小数点演算の）
     - standard model of floating-point arithmetic
     - fl(x∘y) = (x∘y)(1+δ),\|δ\|≤ u（2 章）
   * - カハンの総和
     - Kahan (compensated) summation
     - 失われた下位の桁を補正項に保存して加え戻す総和法（2 章）
   * - ペアごとの総和
     - pairwise summation
     - 部分和を対にして足し合わせる総和法（np.sum）（2 章）
   * - ウェルフォード法
     - Welford's method
     - 平均と偏差の 2 乗和を逐次更新して分散を求める方法（2 章の問 2.5）
   * - オーダー記法
     - big O notation
     - O(h^p)（h→0、誤差）と O(n^q)（n→∞、計算量）（2 章）
   * - 誤差の次数
     - order of accuracy
     - 誤差が O(h^p) で減るときの p（2 章）

3 章 条件数・安定性・収束
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 条件数（相対条件数）
     - (relative) condition number
     - 入力の相対誤差が答えの相対誤差に何倍に拡大されるか。κ\_f(x) =\|x f'(x)/f(x)\|（3 章）
   * - 絶対条件数
     - absolute condition number
     - 絶対誤差どうしの拡大率\|f'(x)\|（3 章）
   * - 悪条件・良条件
     - ill-conditioned / well-conditioned
     - 条件数が大きい／小さい問題（3 章）
   * - 前進誤差
     - forward error
     - 答えの空間での誤差\|ŷ − y\|（3 章）
   * - 後退誤差
     - backward error
     - 計算結果がどれだけずれた入力に対する正確な答えかを表す入力の空間での誤差（3 章）
   * - 後退安定
     - backward stable
     - 後退誤差が常に u の小さな定数倍で抑えられる性質（3 章）
   * - 反復法
     - iterative method
     - 近似解の列を作って真の解に近づける方法（3 章）
   * - 収束次数
     - order of convergence
     - e\_{k+1} ≈ C e\_k^p となる p（3 章）
   * - 1 次収束・超 1 次収束・2 次収束
     - linear / superlinear / quadratic convergence
     - p = 1（0<C<1）、e\_{k+1}/e\_k → 0、p = 2（3 章）
   * - 収束率
     - rate of convergence
     - 1 次収束の定数 C（3 章）
   * - 残差
     - residual
     - 方程式がどれだけ満たされていないか f(x\_k)、b − A x\_k（3 章）
   * - 停止条件
     - stopping criterion
     - 反復を止める条件（更新量・残差・最大反復回数）（3 章）
   * - ヒルベルト行列
     - Hilbert matrix
     - H\_ij = 1/(i+j−1)、悪条件の代表例（3 章で使用、5 章で詳述）
   * - ホーナー法
     - Horner's method
     - 多項式を入れ子の形で評価する方法（3 章）

4 章 非線形方程式
-----------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 囲い込み区間
     - bracket
     - 端点での関数値の符号が異なり、中間値の定理により解を含むことが保証される区間。
   * - 二分法
     - bisection method
     - 囲い込み区間を中点で半分に分け、符号の変わる側を残す操作を繰り返す解法。
   * - 不動点反復
     - fixed-point iteration
     - 方程式を x = g(x) に書き換え、x\_{k+1} = g(x\_k) と反復する解法。
   * - 不動点
     - fixed point
     - x\* = g(x\*) を満たす点。
   * - 縮小写像
     - contraction mapping
     - ある L < 1 について\|g(x) - g(y)\|<= L\|x - y\|を満たす写像。不動点がただ 1 つ存在し、不動点反復が収束する。
   * - くもの巣図
     - cobweb plot
     - y = g(x) と y = x のグラフ上に不動点反復の軌跡を描いた図。
   * - ニュートン法
     - Newton's method (Newton-Raphson method)
     - 接線の零点を次の近似値とする解法。単根では 2 次収束する。
   * - 重根
     - multiple root
     - f(x\*) = f'(x\*) = 0 となる根。ニュートン法は 1 次収束に落ち、解は悪条件になる。
   * - 修正ニュートン法
     - modified Newton's method
     - 重複度 m を使い x\_{k+1} = x\_k - m f/f' とするニュートン法（2 次収束を取り戻す）。
   * - 割線法
     - secant method
     - 導関数を直前 2 点の割線の傾きで置き換えたニュートン法。収束次数は (1+√5)/2。
   * - 効率指数
     - efficiency index
     - 関数の評価 1 回あたりに換算した収束次数。
   * - ブレント法
     - Brent's method
     - 囲い込み区間を保ちつつ逆 2 次補間・割線法を使い、必要に応じて二分法に切り替える解法（scipy.optimize.brentq）。
   * - 逆 2 次補間
     - inverse quadratic interpolation
     - x を y = f(x) の 2 次式として補間し、y = 0 での値を次の近似値とする方法。
   * - 吸引領域
     - basin of attraction
     - 反復法がある解に収束する初期値の集合。
   * - コンパニオン行列
     - companion matrix
     - 固有多項式が与えられた多項式に一致する行列。その固有値が多項式の根になる。
   * - ウィルキンソンの多項式
     - Wilkinson's polynomial
     - (x-1)(x-2)…(x-20)。係数のわずかな変化で根が大きく変わる悪条件の例。
   * - 準ニュートン法
     - quasi-Newton method
     - ヤコビ行列（ヘッセ行列）を前の反復の情報から更新して近似するニュートン法の変形（ブロイデン法など）。
   * - 減速（ダンピング）
     - damping
     - ニュートン法の修正量を残差が減るまで縮めて使う工夫（最も簡単な直線探索）。

5 章 連立一次方程式（直接法）
-----------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 直接法
     - direct method
     - 有限回の演算で連立一次方程式の解を求める方法（消去法・行列の分解）。
   * - ガウスの消去法
     - Gaussian elimination
     - 行の定数倍を他の行から引いて係数行列を上三角行列に変形し、後退代入で解く方法。
   * - 前進消去
     - forward elimination
     - ガウスの消去法で係数行列を上三角行列にする段階。
   * - 後退代入
     - back substitution
     - 上三角の方程式を最後の行から順に解く操作。
   * - 前進代入
     - forward substitution
     - 下三角の方程式を最初の行から順に解く操作。
   * - ピボット
     - pivot
     - 消去で割る対角成分。
   * - 乗数
     - multiplier
     - 消去で第 k 行に掛けて第 i 行から引く数 l\_ik = a\_ik / a\_kk。
   * - 部分ピボット選択
     - partial pivoting
     - 各段で列の絶対値最大の成分をもつ行をピボット行に入れ替える方法。
   * - 完全ピボット選択
     - complete pivoting
     - 行と列の両方を入れ替えて残り全体の最大成分をピボットにする方法。
   * - 増大因子
     - growth factor
     - 消去の途中に現れる成分の最大値と元の行列の成分の最大値の比。
   * - LU 分解
     - LU decomposition
     - 行列を単位下三角行列 L と上三角行列 U の積に分解すること（部分ピボット選択付きでは PA = LU）。
   * - 置換行列
     - permutation matrix
     - 単位行列の行を並べ替えた行列。行の入れ替えを表す。
   * - コレスキー分解
     - Cholesky decomposition
     - 対称正定値行列を A = L L^T（L は対角成分が正の下三角行列）に分解すること。
   * - 三重対角行列
     - tridiagonal matrix
     - 対角とその 1 つ上・1 つ下だけに非零成分をもつ行列。
   * - 帯行列
     - band matrix
     - 対角の近くの帯の中にだけ非零成分をもつ行列。
   * - トーマス法
     - Thomas algorithm (TDMA)
     - 三重対角行列の連立一次方程式をピボット選択なしの LU 分解で O(n) で解く方法。
   * - フィルイン
     - fill-in
     - 分解により元々 0 だった位置に非零成分が生じること。
   * - 優対角行列
     - diagonally dominant matrix
     - 各行で対角成分の絶対値が非対角成分の絶対値の和以上の行列。
   * - 作用素ノルム（誘導ノルム）
     - operator norm (induced norm)
     - ベクトルのノルムから\|\|A\|\|= max\|\|Ax\|\|/\|\|x\|\|で定めた行列のノルム。
   * - 浮動小数点演算の回数
     - flop count
     - 加減乗除の回数で表したアルゴリズムの手間。

6 章 連立一次方程式（反復法）
-----------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 疎行列
     - sparse matrix
     - ほとんどの要素が 0 で、非零要素の値と位置だけを記憶する行列
   * - CSR 形式
     - compressed sparse row
     - 非零要素の値・列番号・各行の開始位置の 3 つの配列で疎行列を表す格納形式
   * - 5 点差分
     - five-point stencil
     - 2 次元ラプラシアンを中心と上下左右の 4 点で近似する差分（14 章でも使用）
   * - ヤコビ法
     - Jacobi method
     - すべての成分を前の反復の値だけから同時に更新する反復法
   * - ガウス・ザイデル法
     - Gauss-Seidel method
     - 更新済みの成分を直ちに使って成分を順に更新する反復法
   * - SOR 法
     - successive over-relaxation
     - ガウス・ザイデル法の更新量を緩和係数 ω 倍する反復法
   * - 緩和係数
     - relaxation parameter
     - SOR 法で更新量にかける係数 ω（0 < ω < 2）
   * - 反復行列
     - iteration matrix
     - 誤差を e\_{k+1} = G e\_k と変換する行列 G = I - M^{-1}A
   * - 最急降下法（連立方程式）
     - steepest descent method
     - 2 次形式の勾配の逆向き（残差の方向）に直線探索する反復法（15 章の勾配降下法と同じ考え方）
   * - A ノルム
     - A-norm (energy norm)
     - 対称正定値行列 A による\|\|e\|\|\_A = sqrt(e^T A e)
   * - A 共役
     - A-conjugate
     - p\_i^T A p\_j = 0（i ≠ j）を満たすこと
   * - 共役勾配法
     - conjugate gradient method (CG)
     - 対称正定値行列の連立方程式を A 共役な方向への直線探索で解くクリロフ部分空間法
   * - クリロフ部分空間
     - Krylov subspace
     - span{r\_0, A r\_0, ..., A^{k-1} r\_0}
   * - 前処理
     - preconditioning
     - A に近く逆行列の作用を安く計算できる M を使い、M^{-1}A の条件数を下げて反復回数を減らすこと
   * - 不完全コレスキー分解・不完全 LU 分解
     - incomplete Cholesky / incomplete LU (IC / ILU)
     - フィルインを捨てながら計算した近似の分解。前処理に使う
   * - GMRES 法
     - generalized minimal residual method
     - クリロフ部分空間で残差の 2 ノルムを最小化する非対称行列向けの反復法
   * - リスタート
     - restart
     - GMRES 法で一定回数ごとに基底を捨ててやり直し、記憶容量を一定に保つこと
   * - 多重格子法
     - multigrid method
     - 粗い格子での補正を組み合わせる解法・前処理（6 章では名前の紹介のみ）

7 章 固有値問題
---------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 固有値問題
     - eigenvalue problem
     - A v = λ v を満たす固有値 λ と固有ベクトル v を求める問題
   * - 一般化固有値問題
     - generalized eigenvalue problem
     - K v = λ M v の形の固有値問題（振動解析など）
   * - べき乗法
     - power method
     - ベクトルに行列を繰り返しかけて絶対値最大の固有値と固有ベクトルを求める方法
   * - 逆反復法（シフト付き）
     - inverse iteration
     - (A - σI)^{-1} にべき乗法を適用し σ に近い固有値を求める方法
   * - シフト
     - shift
     - 固有値を求める反復で A から引く数 σ（μ）
   * - レイリー商反復
     - Rayleigh quotient iteration
     - シフトを毎回レイリー商に更新する逆反復法。対称行列で 3 次収束
   * - ハウスホルダー変換
     - Householder transformation
     - H = I - 2 v v^T / v^T v で表される鏡映（対称な直交行列）
   * - QR 分解
     - QR decomposition
     - 行列を直交行列と上三角行列の積に分解すること（9 章でも使用）
   * - グラム・シュミット法
     - Gram-Schmidt process
     - ベクトルを順に直交化する方法。古典的な形は丸め誤差で直交性を失いやすい
   * - 相似変換
     - similarity transformation
     - S^{-1} A S。固有値を変えない
   * - QR 法
     - QR algorithm
     - A\_k = Q\_k R\_k, A\_{k+1} = R\_k Q\_k を繰り返してすべての固有値を求める方法
   * - 上ヘッセンベルグ行列
     - upper Hessenberg matrix
     - 副対角より下の成分が 0 の行列
   * - ウィルキンソンのシフト
     - Wilkinson shift
     - 右下 2 x 2 部分行列の固有値のうち右下の成分に近いほうを使うシフト
   * - 減次（デフレーション）
     - deflation
     - 収束した固有値を取り除いて小さな行列で計算を続けること
   * - ランチョス法
     - Lanczos method
     - 対称行列のクリロフ部分空間法による固有値計算（eigsh の中身、ARPACK）
   * - シフト・インバート法
     - shift-invert mode
     - (A - σI)^{-1} の固有値を求めることで σ 付近の固有値を求める方法
   * - 固有モード
     - natural mode
     - 固有ベクトルが表す振動の形
   * - 剛体モード
     - rigid body mode
     - 固有値 0 の、変形を伴わない運動（全体の平行移動など）

8 章 補間
---------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 補間
     - interpolation
     - 与えられた点（節点）をすべて通る関数を作ること。
   * - 近似
     - approximation
     - データ点を通ることは求めず、全体として差が小さい関数を求めること。
   * - 節点
     - node
     - 補間で値を与える点 x\_0, ..., x\_n。
   * - ヴァンデルモンド行列
     - Vandermonde matrix
     - A\_ij = x\_i^j を成分とする行列。多項式補間・多項式近似の係数行列で、次数とともに急速に悪条件になる。
   * - ラグランジュ補間
     - Lagrange interpolation
     - 基底多項式 ell\_k(x) の 1 次結合で補間多項式を表す方法。
   * - 補間誤差の式
     - interpolation error formula
     - f(x) - p(x) = f^{(n+1)}(xi) w(x) / (n+1)!。
   * - 節点多項式
     - node polynomial
     - w(x) = prod (x - x\_k)。補間誤差の大きさを節点の配置で決める因子。
   * - 重心形式
     - barycentric form
     - 重み w\_k を使って補間多項式を 1 点あたり O(n) で安定に計算する形。
   * - 差分商
     - divided difference
     - f[x\_0, ..., x\_k]。ニュートン形式の係数。
   * - ニュートン補間
     - Newton interpolation
     - 差分商を係数とする補間多項式の形。節点の追加が容易。
   * - ルンゲ現象
     - Runge phenomenon
     - 等間隔の節点で次数を上げると区間の端で補間多項式が振動し、誤差が発散する現象。
   * - チェビシェフ点
     - Chebyshev nodes
     - チェビシェフ多項式 T\_{n+1} の零点。max\|w(x)\|を最小にする節点。
   * - ルベーグ定数
     - Lebesgue constant
     - max\_x sum\_k\|ell\_k(x)\|。データの誤差が補間で拡大される最大の倍率（補間の条件数）。
   * - 区分線形補間
     - piecewise linear interpolation
     - 隣り合う節点を直線で結ぶ補間。誤差 O(h^2)。
   * - エルミート補間
     - Hermite interpolation
     - 値と導関数の値の両方を合わせる補間。区分 3 次なら誤差 O(h^4)。
   * - 3 次スプライン
     - cubic spline
     - 各小区間で 3 次式、全体で 2 階導関数まで連続な関数。三重対角の連立方程式で求まる。
   * - 自然スプライン
     - natural spline
     - 両端で 2 階導関数を 0 とした 3 次スプライン。
   * - not-a-knot 条件
     - not-a-knot condition
     - 2 番目と最後から 2 番目の節点で 3 階導関数も連続とするスプラインの境界条件（SciPy の CubicSpline の既定）。
   * - 双線形補間
     - bilinear interpolation
     - 格子の四角形の 4 頂点の値から、方向ごとの線形補間を組み合わせる 2 次元の補間。
   * - ドロネー三角形分割
     - Delaunay triangulation
     - 散布点を頂点とする三角形への分割（griddata の基礎）。
   * - 動径基底関数
     - radial basis function (RBF)
     - 点からの距離だけの関数 phi(\|\|x - x\_j\|\|) の 1 次結合による散布データの補間。
   * - PCHIP
     - piecewise cubic Hermite interpolating polynomial
     - 単調性を保つように導関数を推定する区分 3 次エルミート補間。
   * - 外挿
     - extrapolation
     - データの範囲の外で値を推定すること。

9 章 最小二乗法と関数近似
-------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 最小二乗法
     - method of least squares
     - 残差の 2 乗和を最小にするようにモデルのパラメータを決める方法。
   * - 線形最小二乗問題
     - linear least squares problem
     - min\|\|A c - b\|\|\_2 の形の問題（モデルがパラメータについて線形）。
   * - 正規方程式
     - normal equations
     - A^T A c = A^T b。最小二乗解が満たす方程式。条件数が cond(A)^2 になる。
   * - 直交射影
     - orthogonal projection
     - ベクトルを部分空間に垂直に下ろした点。最小二乗解の A c は b の列空間への直交射影。
   * - 縮約 QR 分解
     - reduced (thin) QR decomposition
     - A = QR（Q は m x n で列が正規直交、R は n x n の上三角）。
   * - 特異値分解
     - singular value decomposition (SVD)
     - A = U Sigma V^T。
   * - 特異値
     - singular value
     - SVD の Sigma の対角成分。A^T A の固有値の平方根。
   * - 擬似逆行列
     - Moore-Penrose pseudoinverse
     - A^+ = V Sigma^+ U^T。最小ノルムの最小二乗解を与える。
   * - ランク落ち
     - rank deficiency
     - 行列の列（または行）が 1 次従属であること。
   * - 最小ノルム解
     - minimum-norm solution
     - 最小二乗解のうちノルムが最小のもの。
   * - 数値的なランク
     - numerical rank
     - しきい値より大きい特異値の数。
   * - 打ち切り SVD
     - truncated SVD
     - 小さい特異値の成分を捨てて解を求める方法。
   * - 過学習
     - overfitting
     - モデルが訓練データの雑音にまで合わせ込み、新しいデータでの誤差が大きくなる現象。
   * - 交差検証
     - cross-validation
     - データを分け、訓練に使わなかった部分で誤差を測ってモデルを選ぶ方法。
   * - リッジ回帰（チホノフ正則化）
     - ridge regression (Tikhonov regularization)
     - \|\|A c - b\|\|^2 + lambda\|\|c\|\|^2 を最小にする正則化した最小二乗法。
   * - 正則化パラメータ
     - regularization parameter
     - 正則化の強さ lambda。
   * - フィルター係数
     - filter factor
     - f\_k = sigma\_k^2 / (sigma\_k^2 + lambda)。リッジ回帰が SVD の各成分に掛ける重み。
   * - 直交多項式
     - orthogonal polynomials
     - 重み付きの内積について互いに直交する多項式の列。
   * - ルジャンドル多項式
     - Legendre polynomials
     - [-1, 1]、重み 1 の直交多項式 P\_k。
   * - チェビシェフ多項式
     - Chebyshev polynomials
     - [-1, 1]、重み 1/sqrt(1 - x^2) の直交多項式 T\_k(cos theta) = cos k theta。
   * - チェビシェフ級数
     - Chebyshev series
     - 関数をチェビシェフ多項式で展開したもの。
   * - 非線形最小二乗問題
     - nonlinear least squares problem
     - 残差がパラメータについて非線形な最小二乗問題。
   * - ガウス・ニュートン法
     - Gauss-Newton method
     - 残差を線形化して線形最小二乗問題を繰り返し解く方法。
   * - レーベンバーグ・マーカート法
     - Levenberg-Marquardt method
     - (J^T J + mu I) d = -J^T r で更新量を制御する非線形最小二乗法。
   * - 信頼領域法
     - trust-region method
     - 線形化（モデル）が信頼できる範囲の中で更新量を決める最適化の方法。

10 章 数値微分
--------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 数値微分
     - numerical differentiation
     - 関数値から導関数を近似的に求めること。
   * - 前進差分
     - forward difference
     - (f(x+h) - f(x))/h による 1 次精度の導関数の近似。
   * - 後退差分
     - backward difference
     - (f(x) - f(x-h))/h による 1 次精度の導関数の近似。
   * - 中心差分
     - central difference
     - (f(x+h) - f(x-h))/(2h) による 2 次精度の導関数の近似。
   * - 未定係数法
     - method of undetermined coefficients
     - テイラー展開の係数を比べて差分公式などの係数を連立一次方程式から決める方法。
   * - リチャードソン補外
     - Richardson extrapolation
     - 誤差の形 c h^p を利用して異なる刻み幅の近似値を組み合わせ、誤差の先頭の項を消す方法。
   * - 複素ステップ微分
     - complex-step derivative
     - Im f(x+ih)/h で導関数を求める方法。引き算が無く桁落ちしない。
   * - 自動微分
     - automatic differentiation
     - プログラムの各演算に微分の規則を適用して微分係数を丸め誤差の範囲で厳密に計算する方法。
   * - 前進モード / 後退モード
     - forward mode / reverse mode
     - 自動微分で入力側から（出力側から）連鎖律を適用する方式。
   * - 双対数
     - dual number
     - ε^2 = 0 を満たす ε を用いた数 a + bε。前進モードの自動微分に使う。
   * - サビツキー・ゴレイ法
     - Savitzky–Golay filter
     - 窓内のデータへの多項式の最小二乗近似による平滑化・微分。
   * - 平滑化スプライン
     - smoothing spline
     - 当てはまりと滑らかさの重み付き和を最小にするスプライン。

11 章 数値積分
--------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 数値積分（求積）
     - numerical integration (quadrature)
     - 定積分を関数値の重み付きの和で近似すること。
   * - 節点・重み
     - node / weight
     - 求積公式で関数を評価する点と、その値に掛ける係数。
   * - 精度の次数
     - degree of exactness
     - 求積公式が厳密に積分できる多項式の最大の次数。
   * - 台形則
     - trapezoidal rule
     - 両端の 1 次補間を積分する公式（複合で O(h^2)）。
   * - 中点則
     - midpoint rule
     - 中点の値で積分を近似する公式（複合で O(h^2)）。
   * - シンプソン則
     - Simpson's rule
     - 両端と中点の 2 次補間を積分する公式（3 次まで厳密、複合で O(h^4)）。
   * - 複合公式
     - composite rule
     - 区間を小区間に分けて各小区間に低次の公式を適用する方法。
   * - ニュートン・コーツ公式
     - Newton–Cotes formula
     - 等間隔の節点での補間型の求積公式。高次で負の重みが現れる。
   * - オイラー・マクローリンの公式
     - Euler–Maclaurin formula
     - 台形則の誤差を h の偶数乗と端点の奇数階導関数で表す公式。
   * - ロンバーグ積分
     - Romberg integration
     - 台形則にリチャードソン補外を繰り返す積分法。
   * - ガウス求積 / ガウス・ルジャンドル公式
     - Gaussian quadrature / Gauss–Legendre quadrature
     - 直交多項式の根を節点とし n 点で 2n-1 次まで厳密な公式。
   * - ゴラブ・ウェルシュ法
     - Golub–Welsch algorithm
     - ヤコビ行列の固有値問題としてガウス公式の節点・重みを求める方法。
   * - ガウス・クロンロッド公式
     - Gauss–Kronrod quadrature
     - ガウス公式に節点を追加して誤差推定を可能にした公式（QUADPACK）。
   * - 適応型積分
     - adaptive quadrature
     - 誤差の推定に基づいて必要な所だけ区間を分割する積分法。
   * - 二重指数関数型積分（tanh-sinh 公式）
     - double exponential formula (tanh-sinh quadrature)
     - 変換後の被積分関数が二重指数関数的に減衰する変数変換と台形則による積分法（高橋・森）。
   * - 次元の呪い
     - curse of dimensionality
     - 格子に基づく方法の計算量が次元について指数関数的に増えること。
   * - テンソル積の公式
     - tensor-product rule
     - 1 次元の公式を各軸に適用して作る多次元の求積公式（点の数 n^d）。

12 章 常微分方程式（初期値問題）
--------------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 初期値問題
     - initial value problem
     - 初期時刻の状態を与えて常微分方程式の解を時間方向に求める問題
   * - 局所打ち切り誤差
     - local truncation error
     - 厳密解の上から 1 ステップ進めたときに生じる誤差
   * - 大域誤差
     - global error
     - 初期時刻から計算したときの、ある時刻での近似解と厳密解の差
   * - 後退オイラー法
     - backward Euler method
     - 終点の傾きを使う 1 次の陰解法（A 安定・L 安定）
   * - ルンゲ・クッタ法
     - Runge–Kutta method
     - 1 ステップ内で複数回 f を評価して高い次数を得る 1 段法
   * - ブッチャー表
     - Butcher tableau
     - ルンゲ・クッタ法の係数 a\_ij, b\_i, c\_i を並べた表
   * - 埋め込み型ルンゲ・クッタ法
     - embedded Runge–Kutta method
     - 同じ段から次数の異なる 2 つの解を作り局所誤差を推定する手法
   * - ボガツキ・シャンピーヌ法
     - Bogacki–Shampine method
     - 3 次と 2 次の埋め込み型ルンゲ・クッタ法（solve\_ivp の RK23）
   * - ドルマン・プリンス法
     - Dormand–Prince method
     - 5 次と 4 次の埋め込み型ルンゲ・クッタ法（solve\_ivp の RK45）
   * - 線形多段法
     - linear multistep method
     - 過去の複数のステップの値を使う解法
   * - アダムス・バッシュフォース法
     - Adams–Bashforth method
     - 過去の f の補間多項式を積分する陽的な線形多段法
   * - アダムス・ムルトン法
     - Adams–Moulton method
     - 未来の点も含めた補間多項式を積分する陰的な線形多段法
   * - 予測子・修正子法
     - predictor–corrector method
     - 陽解法で予測し陰解法の式で修正する方法（PECE）
   * - 出発値
     - starting values
     - 多段法の最初の数ステップに必要な値
   * - 零安定性
     - zero-stability
     - 多段法の特性多項式の根が根の条件を満たす性質
   * - 試験方程式
     - test equation
     - 安定性を調べるための y' = λy
   * - 安定性関数
     - stability function
     - 試験方程式で y\_{n+1} = R(z) y\_n となる R(z)
   * - 安定領域
     - region of absolute stability
     - \|R(z)\|≦ 1 となる複素数 z = hλ の集合
   * - A 安定
     - A-stability
     - 安定領域が左半平面全体を含む性質
   * - L 安定
     - L-stability
     - A 安定かつ z → -∞ で R(z) → 0 となる性質
   * - 硬い問題
     - stiff problem
     - 時間スケールの大きく異なる成分を含み、陽解法では安定性のために刻み幅が極端に制限される問題
   * - 後退微分公式
     - backward differentiation formula (BDF)
     - 補間多項式の終点での微分を f に等しいとおく陰的な多段法
   * - ハミルトン系
     - Hamiltonian system
     - q' = ∂H/∂p, p' = -∂H/∂q の形の方程式
   * - シンプレクティック積分法
     - symplectic integrator
     - 相空間の面積（シンプレクティック構造）を保つ数値積分法
   * - シンプレクティック・オイラー法
     - symplectic Euler method
     - 運動量を先に更新する 1 次のシンプレクティック積分法
   * - 速度 Verlet 法
     - velocity Verlet method
     - 2 次のシンプレクティック積分法（Störmer–Verlet 法）
   * - 密出力
     - dense output
     - ステップ間の任意の時刻の値を補間で与える機能
   * - イベント検出
     - event detection
     - 解が条件 g(t, y) = 0 を満たす時刻を求める機能

13 章 常微分方程式（境界値問題）
--------------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 境界値問題
     - boundary value problem
     - 条件が区間の両端に分かれて与えられる微分方程式の問題
   * - ディリクレ条件
     - Dirichlet boundary condition
     - 境界で解の値を指定する条件
   * - ノイマン条件
     - Neumann boundary condition
     - 境界で解の微分の値を指定する条件
   * - ロバン条件
     - Robin boundary condition
     - 境界で解の値と微分の 1 次結合を指定する条件（問 13.5）
   * - シューティング法
     - shooting method
     - 未知の初期値を変えて初期値問題を解き、右端の条件を満たす値を根の探索で求める方法
   * - 多重シューティング法
     - multiple shooting method
     - 区間を分割して各区間でシューティングし、境目の連続条件を連立させる方法（名称のみ）
   * - 差分法
     - finite difference method
     - 微分を差分で置き換えて連立方程式に帰着する方法
   * - 仮想点
     - ghost point
     - ノイマン条件を中心差分で扱うために区間の外に置く格子点
   * - ブラトゥ問題
     - Bratu problem
     - u'' + λe^u = 0 の非線形境界値問題
   * - パラメータ継続法
     - parameter continuation
     - パラメータを少しずつ変え、前の解を初期値として解の枝をたどる方法
   * - 折り返し点
     - turning point (fold)
     - 解の枝が折り返し、ヤコビ行列が特異になるパラメータの値
   * - 選点法
     - collocation method
     - 区間内の点で微分方程式を満たすように多項式の係数を決める方法（solve\_bvp の内部）

14 章 偏微分方程式と差分法
--------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 楕円型・放物型・双曲型
     - elliptic / parabolic / hyperbolic
     - 2 階線形偏微分方程式の 2 階の係数の判別式による分類。
   * - 適切（な問題）
     - well-posed
     - 解が存在し、一意で、データに連続に依存する問題。
   * - ディリクレ境界条件
     - Dirichlet boundary condition
     - 境界で未知関数の値を指定する境界条件。
   * - ノイマン境界条件
     - Neumann boundary condition
     - 境界で法線方向の微分（流束）を指定する境界条件。
   * - ステンシル
     - stencil
     - 差分スキームで 1 点の値を求めるのに使う格子点の組。
   * - FTCS
     - forward time, centered space
     - 時間に前進差分、空間に中心差分を使う陽的な差分スキーム。
   * - 拡散数
     - diffusion number
     - r = αΔt/Δx²。熱方程式の FTCS は r ≤ 1/2 で安定。
   * - フォン・ノイマンの安定性解析
     - von Neumann stability analysis
     - フーリエモードを代入して増幅率\|G\|≤ 1 を調べる安定性の判定法。
   * - 増幅率
     - amplification factor
     - フーリエモードが 1 ステップで何倍になるかを表す G(θ)。
   * - 無条件安定
     - unconditionally stable
     - 刻み幅によらず安定であること。
   * - クランク・ニコルソン法
     - Crank–Nicolson method
     - 空間差分を新旧 2 時刻の平均で評価する 2 次精度の陰解法。
   * - θ 法
     - theta method
     - 陽解法と陰解法を重み θ で混ぜたスキームの族。
   * - 移流方程式
     - advection equation
     - u\_t + c u\_x = 0。形を保って速さ c で運ばれる。
   * - 特性曲線
     - characteristic
     - 双曲型方程式で解の値が伝わる曲線（移流方程式では x − ct = 一定）。
   * - クーラン数
     - Courant number
     - ν = cΔt/Δx。1 ステップで波が進む格子幅の数。
   * - 風上差分
     - upwind scheme
     - 上流側の片側差分を使う移流方程式のスキーム。
   * - CFL 条件
     - Courant–Friedrichs–Lewy condition
     - 数値解の依存領域が厳密解の依存領域を含むという、収束の必要条件。
   * - 修正方程式
     - modified equation
     - 差分スキームが実際により正確に近似している微分方程式（打ち切り誤差の主要項を含む）。
   * - 数値拡散
     - numerical diffusion
     - 打ち切り誤差の 2 階微分項による人工的な拡散。
   * - 数値振動 / 分散
     - numerical oscillation / dispersion
     - 波長により伝播速度が異なることで急な変化の近くに生じる振動。
   * - ラックス・ヴェンドロフ法
     - Lax–Wendroff method
     - 時間のテイラー展開に基づく 2 次精度の移流方程式のスキーム。
   * - ラックス・フリードリクス法
     - Lax–Friedrichs method
     - 中心差分の u\_j を両隣の平均で置き換えた 1 次精度のスキーム（確認問題）。
   * - ゴドノフの定理
     - Godunov's theorem
     - 単調な線形スキームは高々 1 次精度であるという定理。
   * - 流束制限関数
     - flux limiter
     - 解の滑らかさに応じて高次と低次のスキームを切り替える関数。
   * - 製造解の方法
     - method of manufactured solutions
     - 解を先に決めて右辺を作り、プログラムと誤差の次数を検証する方法。
   * - 適合性
     - consistency
     - 局所打ち切り誤差が刻み幅 → 0 で 0 に近づくこと。
   * - ラックスの同等定理
     - Lax equivalence theorem
     - 適切な線形問題で、適合するスキームについて、安定 ⇔ 収束。
   * - 有限体積法
     - finite volume method (FVM)
     - 検査体積での積分形の保存則を離散化する方法。
   * - 検査体積
     - control volume
     - 有限体積法で保存則を立てる小領域。
   * - 有限要素法
     - finite element method (FEM)
     - 弱形式を区分多項式の空間で近似（ガラーキン法）する方法。
   * - 弱形式
     - weak form
     - 試験関数を掛けて積分・部分積分した方程式の形。
   * - ガラーキン法
     - Galerkin method
     - 試行関数と試験関数に同じ関数空間を使う近似法。
   * - 帽子関数
     - hat function
     - 1 つの節点で 1、他の節点で 0 の区分線形の基底関数。
   * - 剛性行列
     - stiffness matrix
     - 有限要素法の係数行列 K\_ij = ∫ φ\_i' φ\_j' dx。
   * - 線の方法
     - method of lines
     - 空間だけを離散化し、常微分方程式系として時間積分する方法。

15 章 モンテカルロ法と最適化
----------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 疑似乱数
     - pseudo-random number
     - 決定論的な漸化式で生成され、統計的に一様乱数とみなせる数列。
   * - シード
     - seed
     - 疑似乱数生成器の初期状態を決める値。同じシードからは同じ乱数列が得られる。
   * - メルセンヌ・ツイスタ
     - Mersenne Twister (MT19937)
     - 周期 2^19937 - 1 をもつ代表的な疑似乱数生成器。
   * - PCG64
     - PCG64 (permuted congruential generator)
     - NumPy の Generator の既定のビット生成器。
   * - 逆関数法
     - inverse transform method
     - 一様乱数を累積分布関数の逆関数に代入して目的の分布の乱数を作る方法。
   * - 棄却法
     - rejection sampling
     - 提案した点を密度の下にあるときだけ採用して目的の分布の乱数を作る方法。
   * - モンテカルロ積分
     - Monte Carlo integration
     - 乱数の標本平均で積分（期待値）を推定する方法。誤差は O(1/√N)。
   * - 標準誤差
     - standard error
     - 推定量の標準偏差の推定値（モンテカルロ法では s/√N）。
   * - 信頼区間
     - confidence interval
     - 指定した確率で真値を含むように作った区間（95 % なら推定値 ± 1.96 × 標準誤差）。
   * - 分散減少法
     - variance reduction
     - 推定量の分散を小さくしてモンテカルロ法の誤差の定数を下げる工夫の総称。
   * - 重点サンプリング
     - importance sampling
     - 別の分布から標本を作り、尤度比で重み付けして期待値を推定する方法。
   * - 制御変量
     - control variate
     - 期待値が既知で推定対象と相関の強い変数を使って分散を減らす方法。
   * - 準モンテカルロ法
     - quasi-Monte Carlo method
     - 低食い違い列を使う積分法。滑らかな関数ではほぼ O(1/N) の誤差。
   * - 低食い違い列
     - low-discrepancy sequence
     - 空間を均等に埋めるように作った決定論的な点列（ソボル列、ハルトン列など）。
   * - 食い違い量
     - discrepancy
     - 点列の偏りの尺度。
   * - ランダムウォーク
     - random walk
     - 独立な乱数の変位を積み重ねた運動。平均二乗変位が時間に比例する。
   * - 平均二乗変位
     - mean square displacement (MSD)
     - 変位の 2 乗の平均。拡散では 2dDt。
   * - 局所解・大域解
     - local / global minimum
     - 近傍で最小の点・定義域全体で最小の点。
   * - ローゼンブロック関数
     - Rosenbrock function
     - 細長く曲がった谷をもつ最適化の試験関数。
   * - 黄金分割探索
     - golden-section search
     - 区間を毎回 0.618 倍に縮める 1 次元の最小化法。
   * - 勾配降下法（最急降下法）
     - gradient descent
     - 負の勾配方向に進む最適化法。
   * - アルミホ条件
     - Armijo condition
     - 直線探索で十分な減少を要求する条件。
   * - バックトラッキング直線探索
     - backtracking line search
     - アルミホ条件を満たすまで歩幅を縮める直線探索。
   * - BFGS 法
     - Broyden-Fletcher-Goldfarb-Shanno method
     - 代表的な準ニュートン法。
   * - L-BFGS 法
     - limited-memory BFGS
     - 最近の数組の更新だけを保持する省メモリ版の BFGS 法。
   * - セカント条件
     - secant condition
     - 準ニュートン法の近似行列に課す条件 B y = s。
   * - KKT 条件
     - Karush-Kuhn-Tucker conditions
     - 制約付き最適化の最適性の必要条件。

16 章 シミュレーションの実践とまとめ
------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - 無次元化
     - nondimensionalization
     - 代表的な尺度で変数を割って単位の無い方程式に直すこと。
   * - 検証
     - verification
     - プログラムが数学モデルを正しく（見積もった精度で）解いているかの確認。
   * - 妥当性確認
     - validation
     - 数学モデルが現実の現象を目的に足る精度で表しているかの確認。
   * - V&V
     - verification and validation
     - 検証と妥当性確認の総称。
   * - 収束試験
     - convergence test
     - 格子・刻み幅を細かくしたときの誤差の次数を理論と比べる試験。
   * - 漸近領域
     - asymptotic range
     - 誤差が C h^p の形で表せるほど h が小さい範囲。
   * - 参照解
     - reference solution
     - 厳しい許容誤差などで求め、厳密解の代わりに使う高精度の解。
   * - ベクトル化
     - vectorization
     - ループの代わりに配列演算でまとめて計算すること。
   * - プロファイリング
     - profiling
     - プログラムのどこに時間がかかっているかを測ること（cProfile）。
   * - 定常状態
     - steady state
     - 時間変化が無くなった状態。熱伝導ではラプラス（ポアソン）方程式の解。
   * - ADI 法
     - alternating direction implicit method
     - 方向ごとに陰的に扱う多次元の陰解法（紹介のみ）。
   * - セパラトリクス
     - separatrix
     - 位相図で振動と回転の軌道を分ける境界の軌道。
   * - ルンゲ・レンツ・ベクトル
     - Runge-Lenz vector
     - ケプラー問題の保存量で、近日点の方向を向くベクトル。
   * - 歳差（近日点移動）
     - precession
     - 軌道の向き（近日点の方向）が回転すること。
   * - 完全楕円積分（第 1 種）
     - complete elliptic integral of the first kind
     - K(m) = ∫\_0^{π/2} dφ / √(1 - m sin^2 φ)。

付録 A 前提知識の確認
---------------------

.. list-table::
   :header-rows: 1
   :widths: 22 26 52

   * - 用語
     - 英語
     - 意味
   * - テイラー展開
     - Taylor expansion
     - 関数を導関数を係数とするべき級数で近似する式（付録 A）
   * - 剰余項（ラグランジュの剰余）
     - remainder (Lagrange form)
     - テイラー展開を打ち切った残りの項（付録 A）
   * - 勾配
     - gradient
     - 偏導関数を並べたベクトル ∇f（付録 A）
   * - ヘッセ行列
     - Hessian
     - 2 階偏導関数を並べた対称行列（付録 A）
   * - ヤコビ行列
     - Jacobian
     - ベクトル値関数の偏導関数を並べた行列（付録 A）
   * - ノルム
     - norm
     - ベクトルや行列の大きさを測る関数（付録 A）
   * - 誘導された行列ノルム
     - induced matrix norm / operator norm
     - max\|\|Ax\|\|/\|\|x\|\|で定める行列ノルム（付録 A）
   * - フロベニウスノルム
     - Frobenius norm
     - 行列の全成分の 2 乗和の平方根（付録 A）
   * - スペクトル半径
     - spectral radius
     - 固有値の絶対値の最大値 ρ(A)（付録 A）
   * - 固有値・固有ベクトル
     - eigenvalue / eigenvector
     - Av = λv を満たす λ と v ≠ 0（付録 A）
   * - 対角化
     - diagonalization
     - A = VΛV^{-1} と書くこと（付録 A）
   * - ゲルシュゴリンの定理
     - Gershgorin circle theorem
     - 固有値が対角成分を中心とする円板の和集合に含まれるという定理（付録 A）
   * - レイリー商
     - Rayleigh quotient
     - x^T A x / x^T x（付録 A）
   * - 対称正定値行列
     - symmetric positive definite matrix
     - すべての x ≠ 0 で x^T A x > 0 となる対称行列（付録 A）
   * - リプシッツ条件
     - Lipschitz condition
     - \|\|f(t,y) − f(t,z)\|\|≤ L\|\|y − z\|\|（付録 A）
   * - ピカール・リンデレフの定理
     - Picard–Lindelöf theorem
     - リプシッツ条件の下で初期値問題の解が存在し一意であるという定理（付録 A）
   * - グロンウォールの不等式
     - Grönwall's inequality
     - 解の差が e^{L(t−t0)} 倍以内に抑えられることを導く不等式（付録 A）
