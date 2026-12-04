#version 300 es
// ド・ブラウンの五重格子法で、ペンローズタイリング（太い菱形と細い菱形）を描く。
//
// 5 方向 e_j（j = 0, ..., 4、72° おき）の平行線の族「y・e_j + γ_j = 整数」を重ねる。
// 方向 r と s の平行線の交点ごとに、交点のまわりの区画の番号 K_j から、
// 頂点が Σ K_j e_j の菱形が 1 枚決まる。画素ごとに近くの交点を調べ、
// その画素を含む菱形を見つけて色を塗る。
//
// uniform 変数
//   u_resolution : canvas の大きさ（画素）
//   u_view       : 表示の中心 (x, y) と倍率 z（ドラッグで移動、ホイールで拡大・縮小）
//   u_scale      : 画面の高さに入る菱形の辺の数のおよその値
//   u_shift      : 平行線の位置のずれ γ_j を変える量（和は 0 のままなので、常にペンローズタイリングになる）
//   u_edges      : 1 なら菱形の辺を描く
//   u_color      : 0 なら菱形の種類で、1 なら菱形の向きで塗り分ける
precision highp float;

uniform vec2 u_resolution;
uniform vec3 u_view;
uniform float u_scale;
uniform float u_shift;
uniform float u_edges;
uniform float u_color;

out vec4 fragColor;

const float TAU = 6.28318530718;

// 方向 j の単位ベクトル e_j
vec2 direction(int j) {
    float a = TAU * float(j) / 5.0;
    return vec2(cos(a), sin(a));
}

// 方向 j の平行線のずれ γ_j。基本の値（和は 0）に、和が 0 の cos(4πj/5) を u_shift 倍して加える
float gamma(int j) {
    float base[5] = float[5](0.1, 0.2, -0.3, -0.15, 0.15);
    return base[j] + 0.5 * u_shift * cos(2.0 * TAU * float(j) / 5.0);
}

// 色相 h（0〜1）から、彩度を抑えた色を作る
vec3 hue(float h) {
    vec3 c = clamp(abs(fract(h + vec3(0.0, 2.0, 1.0) / 3.0) * 6.0 - 3.0) - 1.0, 0.0, 1.0);
    return mix(vec3(0.95), c, 0.55);
}

void main() {
    // 画面の座標（高さが -0.5〜0.5）を、表示の中心と倍率を反映してタイリングの平面の座標にする
    vec2 p = (gl_FragCoord.xy - 0.5 * u_resolution) / u_resolution.y;
    p = p / u_view.z + u_view.xy;
    vec2 x = p * u_scale;
    float pixel = u_scale / (u_resolution.y * u_view.z);  // 1 画素の大きさ（タイリングの平面の単位）

    // タイリングの平面の点 x は、格子の平面のおよそ 2/5 倍の位置 y0 に対応する
    vec2 y0 = 0.4 * x;
    int found = -1;      // 見つかった菱形の向き（方向の組の番号 0〜9）
    bool thick = false;  // 太い菱形か
    float edge = 1.0;    // 菱形の辺までの距離
    int pairIndex = 0;
    for (int r = 0; r < 5; r++) {
        for (int s = r + 1; s < 5; s++) {
            vec2 er = direction(r);
            vec2 es = direction(s);
            float det = er.x * es.y - er.y * es.x;
            float baseR = floor(dot(y0, er) + gamma(r) + 0.5);
            float baseS = floor(dot(y0, es) + gamma(s) + 0.5);
            for (int dr = -2; dr <= 2; dr++) {
                for (int ds = -2; ds <= 2; ds++) {
                    if (found >= 0) {
                        continue;
                    }
                    float kr = baseR + float(dr);
                    float ks = baseS + float(ds);
                    // 2 本の直線 y・e_r = kr - γ_r と y・e_s = ks - γ_s の交点
                    float cr = kr - gamma(r);
                    float cs = ks - gamma(s);
                    vec2 y = vec2(cr * es.y - cs * er.y, er.x * cs - es.x * cr) / det;
                    // 交点のまわりの 4 つの区画のうち、K_r = kr - 1、K_s = ks - 1 の区画の頂点
                    vec2 vertex = vec2(0.0);
                    for (int j = 0; j < 5; j++) {
                        float k;
                        if (j == r) {
                            k = kr - 1.0;
                        } else if (j == s) {
                            k = ks - 1.0;
                        } else {
                            k = floor(dot(y, direction(j)) + gamma(j));
                        }
                        vertex += k * direction(j);
                    }
                    // x - vertex = u e_r + v e_s を解き、0 <= u, v <= 1 なら x はこの菱形の中にある
                    vec2 d = x - vertex;
                    float u = (d.x * es.y - d.y * es.x) / det;
                    float v = (er.x * d.y - er.y * d.x) / det;
                    if (u >= 0.0 && u <= 1.0 && v >= 0.0 && v <= 1.0) {
                        found = pairIndex;
                        thick = (s - r == 1 || s - r == 4);  // 方向の差が 72° なら太い菱形
                        float sinAngle = abs(det);
                        edge = min(min(u, 1.0 - u), min(v, 1.0 - v)) * sinAngle;
                    }
                }
            }
            pairIndex++;
        }
    }

    vec3 color = vec3(1.0);
    if (found >= 0) {
        if (u_color < 0.5) {
            color = thick ? vec3(0.34, 0.71, 0.91) : vec3(0.90, 0.62, 0.0);
        } else {
            color = hue(float(found) / 10.0);
        }
        if (u_edges > 0.5) {
            // 辺の近くを暗くする（線の太さはおよそ 1.5 画素）
            color *= mix(0.15, 1.0, smoothstep(0.5 * pixel, 1.5 * pixel, edge));
        }
    }
    fragColor = vec4(color, 1.0);
}
