#version 300 es
// 複素関数の和で対称な模様を描くフラグメントシェーダー（Farris の手法）.
//
// 画素の位置 z での関数の値 f(z)（複素数）を、偏角を色相、絶対値を明るさとして色にする。
//
//   ロゼット : f(z) = z^n + a e^{iφ} conj(z)^n - z conj(z) + 0.4 z^{2n} conj(z)^n
//              （どの項も「z の指数 - conj(z) の指数」が n の倍数なので、n 回回転の対称性を持つ）
//   壁紙     : 平面波 e^{2πi k·x} を k の回転で平均したもの S_k を 2 つ使い、
//              f = S_{k1} + a e^{iφ} S_{k2} とする（p4m・p6m では鏡映した k の項も加える）
//
// uniform 変数
//   u_resolution : canvas の大きさ（画素）
//   u_view       : 表示の中心 (x, y) と倍率 z（ドラッグで移動、ホイールで拡大・縮小）
//   u_type       : 0 ロゼット、1 p4、2 p4m、3 p6、4 p6m
//   u_n          : ロゼットの回転の位数 n
//   u_a          : 2 つ目の項の係数の大きさ a
//   u_phase      : 2 つ目の項の係数の偏角 φ（ラジアン）
precision highp float;

uniform vec2 u_resolution;
uniform vec3 u_view;
uniform float u_type;
uniform float u_n;
uniform float u_a;
uniform float u_phase;

out vec4 fragColor;

const float PI = 3.14159265358979;

vec2 cmul(vec2 a, vec2 b) {
    return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x);
}

// 複素数 z の整数乗（極形式で計算する）
vec2 cpow(vec2 z, float n) {
    float r = length(z);
    if (r == 0.0) {
        return vec2(0.0);
    }
    float t = atan(z.y, z.x);
    return pow(r, n) * vec2(cos(n * t), sin(n * t));
}

// 波数ベクトル k の平面波を、k を 2π/order ずつ回転させて平均する
vec2 waveSum(vec2 x, vec2 k, int order) {
    vec2 sum = vec2(0.0);
    for (int j = 0; j < 6; j++) {
        if (j >= order) {
            break;
        }
        float a = 2.0 * PI * float(j) / float(order);
        vec2 kr = vec2(k.x * cos(a) - k.y * sin(a), k.x * sin(a) + k.y * cos(a));
        float phase = 2.0 * PI * dot(kr, x);
        sum += vec2(cos(phase), sin(phase));
    }
    return sum / float(order);
}

// HSV（各成分 0〜1）から RGB への変換
vec3 hsv2rgb(vec3 c) {
    vec3 p = abs(fract(c.xxx + vec3(1.0, 2.0 / 3.0, 1.0 / 3.0)) * 6.0 - 3.0);
    return c.z * mix(vec3(1.0), clamp(p - 1.0, 0.0, 1.0), c.y);
}

void main() {
    vec2 x = (gl_FragCoord.xy - 0.5 * u_resolution) / u_resolution.y;
    x = x / u_view.z + u_view.xy;
    int type = int(u_type + 0.5);
    vec2 coef = u_a * vec2(cos(u_phase), sin(u_phase));
    vec2 f;

    if (type == 0) {
        // ロゼット：表示範囲を -1.3〜1.3 程度にする
        vec2 z = 2.6 * x;
        float n = floor(u_n + 0.5);
        vec2 zc = vec2(z.x, -z.y);
        f = cpow(z, n) + cmul(coef, cpow(zc, n)) - cmul(z, zc) + 0.4 * cmul(cpow(z, 2.0 * n), cpow(zc, n));
    } else {
        // 壁紙：格子の周期 1 が画面に 4 つほど並ぶようにする
        vec2 p = 4.0 * x;
        vec2 k1;
        vec2 k2;
        int order;
        if (type <= 2) {
            // 正方格子の逆格子：b1 = (1, 0)、b2 = (0, 1)
            k1 = vec2(1.0, 0.0);
            k2 = vec2(2.0, 1.0);
            order = 4;
        } else {
            // 六方格子の逆格子：b1 = (1, -1/√3)、b2 = (0, 2/√3)
            vec2 b1 = vec2(1.0, -1.0 / sqrt(3.0));
            vec2 b2 = vec2(0.0, 2.0 / sqrt(3.0));
            k1 = b1;
            k2 = 3.0 * b1 + b2;
            order = 6;
        }
        f = waveSum(p, k1, order) + cmul(coef, waveSum(p, k2, order));
        if (type == 2 || type == 4) {
            // 鏡映 (x, y) -> (x, -y) で移した波数ベクトルの項も加える
            f += waveSum(p, vec2(k1.x, -k1.y), order) + cmul(coef, waveSum(p, vec2(k2.x, -k2.y), order));
        }
        f *= 2.0;
    }

    float hue = fract(atan(f.y, f.x) / (2.0 * PI));
    float m = length(f);
    float value = 0.15 + 0.85 * pow(m / (1.0 + m), 0.7);
    fragColor = vec4(hsv2rgb(vec3(hue, 0.85, value)), 1.0);
}
