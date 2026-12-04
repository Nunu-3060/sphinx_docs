#version 300 es
// ポアンカレ円板に双曲タイリング {p, q} を描くフラグメントシェーダー.
//
// 各画素の点を、3 つの鏡（実軸、角 π/p の直線、単位円に直交する円）による
// 鏡映を繰り返して基本三角形の中へ折り畳む。鏡映の回数の偶奇で三角形を
// 2 色に塗り分け、3 つ目の鏡（正 p 角形の辺）の近くを線にする。
//
// uniform 変数
//   u_resolution : canvas の大きさ（画素）
//   u_mouse      : 最後にクリック・ドラッグした位置（画素）。その点が円板の中心に来るように移動する
//   u_p, u_q     : シュレーフリ記号 {p, q}（(p - 2)(q - 2) > 4 のときだけ描く）
//   u_edges      : 1 なら正 p 角形の辺だけを描き、0 なら基本三角形の境界も描く
precision highp float;

uniform vec2 u_resolution;
uniform vec2 u_mouse;
uniform float u_p;
uniform float u_q;
uniform float u_edges;

out vec4 fragColor;

const float PI = 3.14159265358979;

// 複素数の積と割り算（vec2 の x を実部、y を虚部とする）
vec2 cmul(vec2 a, vec2 b) {
    return vec2(a.x * b.x - a.y * b.y, a.x * b.y + a.y * b.x);
}

vec2 cdiv(vec2 a, vec2 b) {
    return vec2(a.x * b.x + a.y * b.y, a.y * b.x - a.x * b.y) / dot(b, b);
}

vec2 conj(vec2 a) {
    return vec2(a.x, -a.y);
}

// 原点を点 a に移す、円板を保つメビウス変換 z -> (z + a) / (1 + conj(a) z)
vec2 mobius(vec2 z, vec2 a) {
    return cdiv(z + a, vec2(1.0, 0.0) + cmul(conj(a), z));
}

void main() {
    // 画面の短いほうの辺が円板の直径（少し余白を取る）になるようにする
    float scale = 0.5 * min(u_resolution.x, u_resolution.y) * 0.96;
    vec2 z = (gl_FragCoord.xy - 0.5 * u_resolution) / scale;
    if (dot(z, z) >= 1.0) {
        fragColor = vec4(1.0);
        return;
    }

    float p = floor(u_p + 0.5);
    float q = floor(u_q + 0.5);
    if ((p - 2.0) * (q - 2.0) <= 4.0) {
        // 双曲平面のタイリングにならない {p, q} は灰色で表示する
        fragColor = vec4(vec3(0.8), 1.0);
        return;
    }

    // マウスの位置 m（円板の座標）にあった点が画面の中心に表示されるように、原点を m に移す変換を施す
    vec2 m = (u_mouse - 0.5 * u_resolution) / scale;
    float len = length(m);
    if (len > 0.95) {
        m *= 0.95 / len;
    }
    z = mobius(z, m);

    // 3 つ目の鏡（円）の中心 (d, 0) と半径 r
    float s = sin(PI / p);
    float c = cos(PI / q);
    float den = sqrt(c * c - s * s);
    float d = c / den;
    float r = s / den;
    vec2 normal = vec2(cos(PI / p + 0.5 * PI), sin(PI / p + 0.5 * PI));  // 鏡 2 の外向きの法線
    float sector = 2.0 * PI / p;

    float count = 0.0;
    for (int i = 0; i < 60; i++) {
        bool moved = false;
        // 回転で偏角を [0, 2π/p) に入れる（回転は鏡映 2 回分なので偶奇は変わらない）
        float k = floor(atan(z.y, z.x) / sector);
        float a = -k * sector;
        z = vec2(z.x * cos(a) - z.y * sin(a), z.x * sin(a) + z.y * cos(a));
        // 鏡 1（実軸）
        if (z.y < 0.0) {
            z.y = -z.y;
            count += 1.0;
            moved = true;
        }
        // 鏡 2（角 π/p の直線）
        float side = dot(z, normal);
        if (side > 0.0) {
            z -= 2.0 * side * normal;
            count += 1.0;
            moved = true;
        }
        // 鏡 3（円）：内側にあれば反転する
        vec2 v = z - vec2(d, 0.0);
        if (dot(v, v) < r * r) {
            z = vec2(d, 0.0) + v * (r * r / dot(v, v));
            count += 1.0;
            moved = true;
        }
        if (!moved) {
            break;
        }
    }

    // 鏡映の回数の偶奇で 2 色に塗り分ける
    vec3 color = mod(count, 2.0) < 0.5 ? vec3(0.35, 0.62, 0.85) : vec3(0.95, 0.75, 0.40);
    // 正 p 角形の辺（鏡 3）からの距離で線を描く
    float edge = abs(length(z - vec2(d, 0.0)) - r);
    color = mix(vec3(0.1), color, smoothstep(0.008, 0.016, edge));
    if (u_edges < 0.5) {
        // 鏡 1・鏡 2 も細い線で描く
        float mirror = min(abs(z.y), abs(dot(z, normal)));
        color = mix(vec3(0.25), color, smoothstep(0.002, 0.006, mirror));
    }
    fragColor = vec4(color, 1.0);
}
