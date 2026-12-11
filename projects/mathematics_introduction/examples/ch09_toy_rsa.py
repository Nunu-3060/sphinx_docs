"""小さな素数で RSA 暗号のしくみを試す (教育用のおもちゃ. 安全ではない).

目的:
    RSA 暗号の鍵生成・暗号化・復号が、合同算術とオイラーの定理だけで動くことを確かめる。

注意:
    これは仕組みを理解するための教育用のプログラムであり、安全ではない。
    素数が小さいので n はすぐに素因数分解でき、秘密鍵が求まってしまう。
    また、実用の RSA に必須のパディング (OAEP など) を行っていない。
    実際の暗号には、検証された暗号ライブラリーを使うこと。

方法:
    2 つの素数 p, q から n = pq と φ(n) = (p - 1)(q - 1) を作り、公開指数 e に対して
    ed ≡ 1 (mod φ(n)) となる秘密指数 d を求める。d は Python 組み込みの pow(e, -1, phi) で求め、
    自前で実装した拡張ユークリッドの互除法による結果と一致することも確かめる。
    暗号化は c = m^e mod n、復号は m = c^d mod n である。

実行方法:
    python ch09_toy_rsa.py

関連する章:
    第 9 章 数論 (合同算術、ユークリッドの互除法、RSA 暗号)
"""

from typing import NamedTuple


class KeyPair(NamedTuple):
    """RSA の鍵. 公開鍵は (n, e)、秘密鍵は (n, d)."""

    n: int
    e: int
    d: int


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """拡張ユークリッドの互除法. ax + by = g = gcd(a, b) となる (g, x, y) を返す."""
    x0, y0, x1, y1 = 1, 0, 0, 1
    while b != 0:
        q, r = divmod(a, b)
        a, b = b, r
        x0, x1 = x1, x0 - q * x1
        y0, y1 = y1, y0 - q * y1
    return a, x0, y0


def mod_inverse(e: int, m: int) -> int:
    """拡張ユークリッドの互除法で、e の m を法とする逆数を求める."""
    g, x, _ = extended_gcd(e, m)
    if g != 1:
        raise ValueError(f'{e} と {m} は互いに素ではないので逆数は存在しない')
    return x % m


def generate_keys(p: int, q: int, e: int) -> KeyPair:
    """素数 p, q と公開指数 e から鍵を作る."""
    n = p * q
    phi = (p - 1) * (q - 1)
    d = pow(e, -1, phi)  # ed ≡ 1 (mod φ(n)) となる d (Python 3.8 以降)
    assert d == mod_inverse(e, phi), '自前の実装と結果が一致しない'
    return KeyPair(n, e, d)


def encrypt(m: int, key: KeyPair) -> int:
    """公開鍵 (n, e) で平文 m (0 ≤ m < n) を暗号化する."""
    return pow(m, key.e, key.n)


def decrypt(c: int, key: KeyPair) -> int:
    """秘密鍵 (n, d) で暗号文 c を復号する."""
    return pow(c, key.d, key.n)


def main() -> None:
    """鍵を作り、メッセージを 1 文字ずつ暗号化して復号する."""
    p, q, e = 61, 53, 17
    print(f'gcd(240, 46) の計算: (g, x, y) = {extended_gcd(240, 46)}')
    key = generate_keys(p, q, e)
    print(f'p = {p}, q = {q}, n = {key.n}, phi(n) = {(p - 1) * (q - 1)}')
    print(f'公開鍵 (n, e) = ({key.n}, {key.e}), 秘密鍵 d = {key.d}')
    print(f'確認: e * d mod phi(n) = {key.e * key.d % ((p - 1) * (q - 1))}')

    message = 'HELLO'
    plain = [ord(ch) for ch in message]  # 文字コード (n より小さい) を平文とする
    cipher = [encrypt(m, key) for m in plain]
    restored = ''.join(chr(decrypt(c, key)) for c in cipher)
    print(f'平文     : {message} -> {plain}')
    print(f'暗号文   : {cipher}')
    print(f'復号結果 : {restored}')


if __name__ == '__main__':
    main()
