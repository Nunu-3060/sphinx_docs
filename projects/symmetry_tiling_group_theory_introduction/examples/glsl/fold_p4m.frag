#version 300 es
// 鏡映による折り畳みで、壁紙群 p1・pm・pmm・p4m の模様を描くフラグメントシェーダー.
//
// セルの中心を原点とする局所座標 f（-0.5〜0.5）を、abs（座標軸に関する鏡映）と
// x・y の入れ替え（対角線に関する鏡映）で 1 つの領域に折り畳み、そこに旗を描く。
// 折り畳みを増やすほど、基本領域が小さくなり、対称性が高くなる。
//
// uniform 変数
//   u_resolution : canvas の大きさ（画素）
//   u_view       : 表示の中心 (x, y) と倍率 z（ドラッグで移動、ホイールで拡大・縮小）
//   u_group      : 0 p1、1 pm、2 pmm、3 p4m
//   u_mirrors    : 1 なら鏡映の軸を描く
//   u_domain     : 1 なら基本領域を塗る
precision highp float;

uniform vec2 u_resolution;
uniform vec3 u_view;
uniform float u_group;
uniform float u_mirrors;
uniform float u_domain;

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
    vec2 q = p * 4.0;
    pixelSize = 4.0 / (u_resolution.y * u_view.z);
    vec2 g = fract(q) - 0.5;   // セルの中心を原点とする局所座標（折り畳む前）
    vec2 f = g;
    int group = int(u_group + 0.5);

    // 折り畳み：群が大きくなるほど、使う鏡映が増える
    if (group >= 1) {
        f.x = abs(f.x);        // 鏡映の軸 x = 0（pm）
    }
    if (group >= 2) {
        f.y = abs(f.y);        // 鏡映の軸 y = 0（pmm）
    }
    if (group >= 3 && f.y > f.x) {
        f = f.yx;              // 鏡映の軸 y = x（p4m）
    }

    vec3 color = vec3(0.96, 0.95, 0.90);
    if (u_domain > 0.5 && all(lessThan(abs(g - f), vec2(1e-6)))) {
        // 基本領域：折り畳みで動かなかった点の集まり
        color = vec3(0.82, 0.92, 0.82);
    }
    color = paint(color, vec3(0.0, 0.45, 0.70), sdFlag(f, vec2(0.28, 0.04), 0.2));

    if (u_mirrors > 0.5 && group >= 1) {
        // 鏡映の軸を朱色の線で描く（セルの境界も鏡映の軸になる）
        float d = min(abs(g.x), 0.5 - abs(g.x));
        if (group >= 2) {
            d = min(d, min(abs(g.y), 0.5 - abs(g.y)));
        }
        if (group >= 3) {
            d = min(d, min(abs(g.x - g.y), abs(g.x + g.y)) / sqrt(2.0));
        }
        color = paint(color, vec3(0.84, 0.37, 0.0), d - 0.008);
    }
    fragColor = vec4(color, 1.0);
}
