#version 300 es
// fract による平行移動の繰り返し（壁紙群 p1）を描くフラグメントシェーダー.
//
// 座標を fract で 0〜1 に折り返すと、すべての正方形のセルで同じ局所座標が得られる。
// そこに 1 つの「旗」を描くだけで、平面全体に平行移動で並んだ模様になる。
//
// uniform 変数
//   u_resolution : canvas の大きさ（画素）
//   u_view       : 表示の中心 (x, y) と倍率 z（ドラッグで移動、ホイールで拡大・縮小）
//   u_cells      : 画面の高さに並ぶセルの数
//   u_cellcolor  : 1 ならセルの番号（平行移動の回数）で背景の色を変える
//   u_grid       : 1 ならセルの境界を描く
precision highp float;

uniform vec2 u_resolution;
uniform vec3 u_view;
uniform float u_cells;
uniform float u_cellcolor;
uniform float u_grid;

out vec4 fragColor;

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
    p = p / u_view.z + u_view.xy;
    vec2 q = p * u_cells;
    pixelSize = u_cells / (u_resolution.y * u_view.z);

    vec2 cell = floor(q);   // セルの番号（何回平行移動したか）
    vec2 f = fract(q);      // セルの中の局所座標（0〜1）

    vec3 color = vec3(0.96, 0.95, 0.90);
    if (u_cellcolor > 0.5) {
        // 番号 (i, j) から決まる色。同じ番号のセルは同じ色になる
        vec3 tint = 0.5 + 0.5 * cos(vec3(0.0, 2.0, 4.0) + 0.9 * cell.x + 1.7 * cell.y);
        color = mix(color, tint, 0.35);
    }
    // 局所座標に旗を 1 つ描く
    color = paint(color, vec3(0.0, 0.45, 0.70), sdFlag(f, vec2(0.3, 0.2), 0.6));
    if (u_grid > 0.5) {
        // セルの境界（局所座標が 0 または 1 に近いところ）
        vec2 g = min(f, 1.0 - f);
        color = paint(color, vec3(0.5), min(g.x, g.y) - 0.01);
    }
    fragColor = vec4(color, 1.0);
}
