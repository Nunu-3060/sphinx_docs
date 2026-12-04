#version 300 es
// 万華鏡：ロゼット群 C_n と D_n の模様を描くフラグメントシェーダー（第 7 章）
//
// 画素の位置を、回転（と鏡映）で「基本領域」（中心角 2π/n の扇形、
// 鏡映を含めるならその半分の中心角 π/n の扇形）に折り畳んでから、
// 対称性を持たない模様（円と円弧）の色を調べる。どの画素も基本領域の
// 同じ模様を参照するので、出来上がる模様は C_n または D_n の対称性を持つ。
//
// uniform 変数
//   u_resolution  canvas の大きさ（画素）
//   u_time        経過時間（秒）。模様の円をゆっくり動かす
//   u_view        表示の中心 (x, y) と倍率 z（ドラッグで移動、ホイールで拡大・縮小）
//   u_n           回転の位数 n（2〜12）
//   u_mirror      1 なら鏡映を含める（D_n）、0 なら回転だけ（C_n）
//   u_lines       1 なら鏡映の軸と基本領域の境界を表示する
precision highp float;

uniform vec2 u_resolution;
uniform float u_time;
uniform vec3 u_view;
uniform float u_n;
uniform float u_mirror;
uniform float u_lines;

out vec4 fragColor;

const float PI = 3.14159265358979;

// 模様に使う色（Okabe-Ito の配色）
const vec3 BLUE = vec3(0.0, 0.447, 0.698);
const vec3 ORANGE = vec3(0.902, 0.624, 0.0);
const vec3 GREEN = vec3(0.0, 0.620, 0.451);
const vec3 PURPLE = vec3(0.800, 0.475, 0.655);
const vec3 BACKGROUND = vec3(0.97, 0.96, 0.93);

// 点 p（基本領域に折り畳んだ後の位置）の模様の色を返す。
// 模様そのものは対称性を持たないように、円の位置と大きさをばらばらにしてある。
vec3 motif(vec2 p, float t) {
    vec3 color = BACKGROUND;
    // 中心が少しずつ動く 4 つの円
    vec2 c1 = vec2(0.30 + 0.04 * sin(t * 0.7), 0.06 + 0.03 * cos(t * 0.5));
    vec2 c2 = vec2(0.17 + 0.03 * cos(t * 0.6), 0.10 + 0.02 * sin(t * 0.9));
    vec2 c3 = vec2(0.40 + 0.03 * sin(t * 0.4), 0.17 + 0.03 * sin(t * 0.8));
    vec2 c4 = vec2(0.08, 0.02 + 0.015 * sin(t * 1.1));
    float aa = 0.004;  // 輪郭をなめらかにする幅
    color = mix(color, BLUE, smoothstep(0.075 + aa, 0.075, length(p - c1)));
    color = mix(color, ORANGE, smoothstep(0.045 + aa, 0.045, length(p - c2)));
    color = mix(color, GREEN, smoothstep(0.05 + aa, 0.05, length(p - c3)));
    color = mix(color, PURPLE, smoothstep(0.03 + aa, 0.03, length(p - c4)));
    // 円弧の線（中心 (0.25, -0.05)、半径 0.2 の円の一部）
    float arc = abs(length(p - vec2(0.25, -0.05)) - 0.2);
    color = mix(color, vec3(0.15), smoothstep(0.007 + aa, 0.007, arc));
    return color;
}

void main() {
    // 画面の座標（高さが -0.5〜0.5）を、表示の中心と倍率で変換する
    vec2 p = (gl_FragCoord.xy - 0.5 * u_resolution) / u_resolution.y;
    p = p / u_view.z + u_view.xy;

    float n = floor(u_n + 0.5);
    float sector = 2.0 * PI / n;  // 回転の角度 2π/n
    float r = length(p);
    float a = atan(p.y, p.x);  // -π〜π

    // 回転で、偏角を 0〜2π/n の範囲に折り畳む（C_n）
    a = mod(a, sector);
    // 鏡映を含めるなら、さらに扇形の二等分線で折り返して 0〜π/n にする（D_n）
    if (u_mirror > 0.5) {
        a = min(a, sector - a);
    }
    vec2 q = r * vec2(cos(a), sin(a));
    vec3 color = motif(q, u_time);

    // 鏡映の軸（D_n）または基本領域の境界（C_n）を細い線で描く
    if (u_lines > 0.5) {
        float pixel = 1.0 / (u_resolution.y * u_view.z);
        float width = u_mirror > 0.5 ? sector * 0.5 : sector;
        float b = mod(atan(p.y, p.x), width);
        float d = r * sin(min(b, width - b));  // 最も近い境界の半直線までの距離
        vec3 lineColor = u_mirror > 0.5 ? vec3(0.835, 0.369, 0.0) : vec3(0.4);
        color = mix(color, lineColor, smoothstep(1.5 * pixel, 0.5 * pixel, d));
    }
    fragColor = vec4(color, 1.0);
}
