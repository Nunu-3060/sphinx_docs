#version 300 es
// 六角格子の座標と回転の折り畳みで、壁紙群 p6・p6m の模様を描くフラグメントシェーダー.
//
// 1. 点を、最も近い六角格子の点（正六角形のセルの中心）からの相対座標に直す。
// 2. 偏角を 60° ごとに折り畳む（p6）。p6m ではさらに 30° の直線で鏡映する。
// 3. 折り畳んだ座標に旗を描く。
//
// uniform 変数
//   u_resolution : canvas の大きさ（画素）
//   u_view       : 表示の中心 (x, y) と倍率 z（ドラッグで移動、ホイールで拡大・縮小）
//   u_group      : 0 p6、1 p6m
//   u_size       : 旗の大きさ
//   u_cells      : 1 なら正六角形のセルの境界を描く
precision highp float;

uniform vec2 u_resolution;
uniform vec3 u_view;
uniform float u_group;
uniform float u_size;
uniform float u_cells;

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

// 点 p に最も近い六角格子の点からの相対座標を返す.
// 格子の点は (i, j√3) と (i + 1/2, (j + 1/2)√3)（隣どうしの距離は 1）である。
// 2 つの長方形の格子それぞれで最も近い点を求め、近いほうを選ぶ。
vec2 hexLocal(vec2 p) {
    vec2 r = vec2(1.0, sqrt(3.0));
    vec2 h = 0.5 * r;
    vec2 a = mod(p, r) - h;
    vec2 b = mod(p - h, r) - h;
    return dot(a, a) < dot(b, b) ? a : b;
}

void main() {
    vec2 p = (gl_FragCoord.xy - 0.5 * u_resolution) / u_resolution.y;
    p = p / u_view.z + u_view.xy;
    vec2 local = hexLocal(p * 2.0);
    pixelSize = 2.0 / (u_resolution.y * u_view.z);

    // 偏角を 0〜60° に折り畳む（6 回回転）
    float sector = PI / 3.0;
    float angle = mod(atan(local.y, local.x), sector);
    if (u_group > 0.5) {
        // 30° の直線に関する鏡映（p6m）
        angle = min(angle, sector - angle);
    }
    vec2 f = length(local) * vec2(cos(angle), sin(angle));

    vec3 color = vec3(0.96, 0.95, 0.90);
    color = paint(color, vec3(0.0, 0.62, 0.45), sdFlag(f, vec2(0.25, 0.01), u_size));
    if (u_cells > 0.5) {
        // 正六角形のセルの境界：3 つの辺の方向に測った中心からの距離の最大値が 1/2 に近いところ
        float edge = 0.0;
        for (int k = 0; k < 3; k++) {
            float t = float(k) * sector;
            edge = max(edge, abs(dot(local, vec2(cos(t), sin(t)))));
        }
        color = paint(color, vec3(0.5), abs(edge - 0.5) - 0.006);
    }
    fragColor = vec4(color, 1.0);
}
