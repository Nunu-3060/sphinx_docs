#version 300 es
// 回転の折り畳みの仕組みを示すフラグメントシェーダー.
//
// 極座標 (r, θ) の偏角 θ を 2π/n で割った余りに置き換えると、すべての扇形で
// 同じ局所座標が得られ、n 回回転の対称性を持つ模様（巡回群 C_n）になる。
// 扇形の中央の直線で鏡映すると、二面体群 D_n の模様になる。
// 「回転の回数で色分け」を選ぶと、各点を基本の扇形に移すのに何回回転したか
// （商 k = floor(θ / (2π/n))）で色を付ける。
//
// uniform 変数
//   u_resolution : canvas の大きさ（画素）
//   u_n          : 回転の位数 n
//   u_mirror     : 1 なら鏡映も使う（D_n）
//   u_mode       : 0 模様、1 回転の回数で色分け
//   u_sectors    : 1 なら扇形の境界を描く
precision highp float;

uniform vec2 u_resolution;
uniform float u_n;
uniform float u_mirror;
uniform float u_mode;
uniform float u_sectors;

out vec4 fragColor;

const float PI = 3.14159265358979;

// 線分 a-b までの距離
float sdSegment(vec2 p, vec2 a, vec2 b) {
    vec2 pa = p - a;
    vec2 ba = b - a;
    float h = clamp(dot(pa, ba) / dot(ba, ba), 0.0, 1.0);
    return length(pa - ba * h);
}

// 三角形 p0-p1-p2 までの符号付き距離（内側が負）
float sdTriangle(vec2 p, vec2 p0, vec2 p1, vec2 p2) {
    vec2 e0 = p1 - p0;
    vec2 e1 = p2 - p1;
    vec2 e2 = p0 - p2;
    vec2 v0 = p - p0;
    vec2 v1 = p - p1;
    vec2 v2 = p - p2;
    vec2 pq0 = v0 - e0 * clamp(dot(v0, e0) / dot(e0, e0), 0.0, 1.0);
    vec2 pq1 = v1 - e1 * clamp(dot(v1, e1) / dot(e1, e1), 0.0, 1.0);
    vec2 pq2 = v2 - e2 * clamp(dot(v2, e2) / dot(e2, e2), 0.0, 1.0);
    float s = sign(e0.x * e2.y - e0.y * e2.x);
    vec2 d = min(min(vec2(dot(pq0, pq0), s * (v0.x * e0.y - v0.y * e0.x)),
                     vec2(dot(pq1, pq1), s * (v1.x * e1.y - v1.y * e1.x))),
                     vec2(dot(pq2, pq2), s * (v2.x * e2.y - v2.y * e2.x)));
    // 3 辺すべての内側（d.y > 0）なら負、それ以外は正（sign(0) = 0 で境界の延長線上が 0 にならないようにする）
    return d.y > 0.0 ? -sqrt(d.x) : sqrt(d.x);
}

// 点 base に立てた高さ h の「旗」までの符号付き距離（旗は右向き。向きで鏡映が分かる）
float sdFlag(vec2 p, vec2 base, float h) {
    float pole = sdSegment(p, base, base + vec2(0.0, h)) - 0.06 * h;
    float cloth = sdTriangle(p, base + vec2(0.0, h), base + vec2(0.0, 0.45 * h), base + vec2(0.6 * h, 0.75 * h));
    return min(pole, cloth);
}

// 1 画素の大きさ（模様の座標で測ったもの）。main の最初で設定する
float pixelSize;

// 符号付き距離 d の図形を、背景 bg の上に色 fg で塗る（境界を 1 画素の幅でなめらかにする）
vec3 paint(vec3 bg, vec3 fg, float d) {
    return mix(fg, bg, smoothstep(-0.5 * pixelSize, 0.5 * pixelSize, d));
}

void main() {
    vec2 p = (gl_FragCoord.xy - 0.5 * u_resolution) / u_resolution.y;
    pixelSize = 1.0 / u_resolution.y;
    float n = floor(u_n + 0.5);
    float sector = 2.0 * PI / n;

    float theta = atan(p.y, p.x);
    if (theta < 0.0) {
        theta += 2.0 * PI;             // 0〜2π にそろえる
    }
    float k = floor(theta / sector);   // 何回回転すれば基本の扇形に入るか
    float local = theta - k * sector;  // 基本の扇形の中での偏角
    bool mirrored = false;
    if (u_mirror > 0.5 && local > 0.5 * sector) {
        local = sector - local;        // 扇形の中央の直線で鏡映する
        mirrored = true;
    }
    vec2 f = length(p) * vec2(cos(local), sin(local));

    vec3 color = vec3(0.96, 0.95, 0.90);
    if (u_mode > 0.5) {
        // 回転の回数 k ごとに色を変え、鏡映した側は暗くする
        color = 0.55 + 0.4 * cos(vec3(0.0, 2.1, 4.2) + 2.0 * PI * k / n);
        if (mirrored) {
            color *= 0.75;
        }
    }
    // 基本の扇形の中に、大小 2 つの旗を描く
    color = paint(color, vec3(0.0, 0.45, 0.70), sdFlag(f, vec2(0.2, 0.01), 0.09));
    color = paint(color, vec3(0.8, 0.47, 0.65), sdFlag(f, vec2(0.36, 0.01), 0.07));
    if (u_sectors > 0.5) {
        // 扇形の境界（回転で移り合う領域の境目）
        float d = length(p) * abs(sin(theta - k * sector));
        d = min(d, length(p) * abs(sin(theta - (k + 1.0) * sector)));
        color = paint(color, vec3(0.5), d - 0.002);
    }
    fragColor = vec4(color, 1.0);
}
