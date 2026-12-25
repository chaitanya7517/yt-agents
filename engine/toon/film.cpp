// film.cpp - 5 second test: Chai Chacha tells us that his whole world is only code.
// film ASSETDIR first last width height scale spp threads  -> raw rgb24 frames on stdout
#include "chacha.hpp"
#include <atomic>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <string>
#include <thread>
#ifdef _WIN32
#include <fcntl.h>
#include <io.h>
#endif

const float FPS = 24, T_RUKO = .41f, T_YE = 1.13f, T_NAKLI = 1.95f, T_SIRF = 3.02f, T_CODE = 3.35f;
const V3 SUN = norm(V3{-.62f, .74f, -.50f}), SUNC{2.55f, 1.98f, 1.30f};
std::vector<unsigned char> sign; std::vector<float> mouthv;

// ---------- the street ----------
void street(World& w, float t) {
  auto H = hex; w.box({0, -.5f, 14}, {30, .5f, 30}, H(0xc79a6b), COBBLE);
  int wallc[4] = {0xd98f86, 0xe9c78a, 0xb9cfae, 0xd9a273}, shut[4] = {0x2d6f77, 0x9a3b2c, 0x3b5b8c, 0x4f7a3f};
  for (int sd = -1; sd <= 1; sd += 2) for (int b = 0; b < 5; b++) {
    float z0 = 1.2f + b * 3.1f + (sd > 0 ? .6f : 0), X = sd * (2.05f + .16f * ((b * 7 + sd) & 1)), hh = 2.7f + 1.1f * hash2(b, sd, 3); int k = (b * 2 + (sd > 0)) & 3; V3 wc = H(wallc[k]);
    w.box({X + sd * 1.2f, hh, z0}, {1.2f, hh, 1.5f}, wc, PLASTER); w.box({X - sd * .02f, .22f, z0}, {.06f, .22f, 1.52f}, wc * .55f, PLASTER);
    for (float y : {2.55f, 2 * hh - .12f}) w.box({X - sd * .08f, y, z0}, {.13f, .075f, 1.54f}, H(0xf3e2c0), PLASTER);
    for (int i = -4; i <= 4; i++) w.box({X - sd * .10f, 2.43f, z0 + i * .34f}, {.09f, .05f, .05f}, H(0xf3e2c0));
    for (int f = 0; f < 2; f++) for (int c = -1; c <= 1; c += 2) { // arched windows with shutters
      float y = f ? 3.5f : 1.25f, z = z0 + c * .74f, x = X - sd * .015f; if (sd > 0 && b == 0 && !f) continue;
      w.box({x, y, z}, {.03f, .50f, .30f}, H(0x2a1a22)); w.cyl({x, y + .50f, z}, .30f, .03f, H(0x2a1a22), PLAIN, 1, 0, 0, PI / 2); w.cyl({x + sd * .012f, y + .50f, z}, .37f, .03f, H(0xf3e2c0), PLAIN, 1, 0, 0, PI / 2);
      for (int s = -1; s <= 1; s += 2) { w.box({x - sd * .10f, y, z + s * .38f}, {.025f, .50f, .15f}, H(shut[k]), WOOD, sd * s * .75f); w.box({x - sd * .02f, y, z + s * .335f}, {.05f, .53f, .035f}, H(0xf3e2c0)); }
      w.box({x - sd * .10f, y - .55f, z}, {.14f, .045f, .44f}, H(0xf3e2c0));
      if (f) { for (int i = 0; i < 6; i++) w.cyl({x - sd * .20f, y - .36f, z - .36f + i * .145f}, .016f, .16f, H(shut[k])); w.box({x - sd * .20f, y - .19f, z}, {.028f, .024f, .42f}, H(shut[k]));
        for (int i = 0; i < 5; i++) w.ell({x - sd * .20f, y - .44f + .03f * (i & 1), z - .3f + i * .15f}, {.08f, .07f, .08f}, H(i & 1 ? 0x4f8f3a : 0x6fae45), LEAF); }
      else for (int i = 0; i < 2; i++) { w.cyl({x - sd * .12f, y - .42f, z - .16f + i * .32f}, .06f, .08f, H(0xb5552e), PLAIN, 1.35f); w.ell({x - sd * .12f, y - .27f, z - .16f + i * .32f}, {.10f, .11f, .10f}, H(0x4f8f3a), LEAF); }
    }
    w.ell({X + sd * .9f, 2 * hh + .05f, z0}, {.62f, .66f, .62f}, H(0xf3e2c0), PLASTER); w.cyl({X + sd * .9f, 2 * hh + .85f, z0}, .035f, .22f, H(0xffc53d), METAL, .2f);
  }
  // chai stall on the right
  V3 S{1.52f, 0, 1.25f}; w.box({S.x, .42f, S.z}, {.52f, .42f, .85f}, H(0x2f7f86), WOOD); w.box({S.x - .03f, .87f, S.z}, {.60f, .035f, .93f}, H(0x9a5a2f), WOOD);
  for (float dz : {-.86f, .86f}) w.cyl({S.x - .48f, 1.45f, S.z + dz}, .032f, .60f, H(0x7a3f22), WOOD);
  w.box({S.x - .10f, 2.10f, S.z}, {.74f, .022f, 1.05f}, H(0xe2412f), STRIPE, 0, 0, .30f); for (int i = 0; i < 9; i++) { float z = S.z - .93f + i * .2325f; w.cyl({S.x - .80f, 1.855f, z}, .115f, .012f, i & 1 ? H(0xfff2da) : H(0xe2412f), CLOTH, 1, 0, 0, PI / 2); }
  int si = w.box({S.x - .56f, .47f, S.z}, {.02f, .23f, .74f}, H(0x8c1f2e), SIGN); w.p[si].col2 = H(0xffd65a);
  for (int i = 0; i < 5; i++) { float z = S.z - .62f + i * .24f; V3 j = H((int[]){0xf2a33a, 0xd9552f, 0xf4d58a, 0x8a4b2a, 0xe88c9a}[i]); w.cyl({S.x + .10f, 1.05f, z}, .088f, .14f, j); w.cyl({S.x + .10f, 1.21f, z}, .075f, .028f, H(0xc9302c), METAL); }
  auto kettle = [&](V3 c, float s) { w.ell(c + V3{0, .15f * s, 0}, {.19f * s, .155f * s, .19f * s}, H(0xd9a036), METAL); w.cyl(c + V3{0, .02f * s, 0}, .13f * s, .02f * s, H(0xa8742a), METAL); w.cyl(c + V3{0, .30f * s, 0}, .10f * s, .018f * s, H(0xf0c050), METAL); w.ell(c + V3{0, .345f * s, 0}, {.032f * s, .032f * s, .032f * s}, H(0x3a2020)); w.cyl(c + V3{-.22f * s, .20f * s, 0}, .045f * s, .12f * s, H(0xd9a036), METAL, .5f, 0, 0, .85f);
    for (int i = 0; i < 9; i++) { float a = PI * (i + .5f) / 9; w.cyl(c + V3{std::cos(a) * .165f * s, .28f * s + std::sin(a) * .19f * s, 0}, .015f * s, .036f * s, H(0x3a2020), PLAIN, 1, 0, 0, a); } };
  kettle({S.x - .28f, .905f, S.z - .52f}, .95f); for (int i = 0; i < 4; i++) w.cyl({S.x - .42f, .955f, S.z - .12f + i * .15f}, .036f, .05f, H(0xb5552e), PLAIN, 1.3f);
  // foreground stool with a kettle (near the lens, soft focus), sacks, pots, crate
  w.cyl({-.98f, .30f, -1.05f}, .24f, .30f, H(0x7a3f22), WOOD, .85f); kettle({-.98f, .60f, -1.05f}, 1.05f);
  w.ell({-1.55f, .30f, .75f}, {.34f, .36f, .30f}, H(0xd9b98a), PLASTER); w.ell({-1.55f, .57f, .75f}, {.22f, .10f, .20f}, H(0xd23c1e), LEAF); w.ell({-1.30f, .22f, 1.35f}, {.30f, .28f, .28f}, H(0xcdaa78), PLASTER); w.ell({-1.30f, .43f, 1.35f}, {.19f, .09f, .18f}, H(0xf2b61e), LEAF);
  w.box({-1.52f, .22f, 2.1f}, {.27f, .22f, .27f}, H(0xa86a35), WOOD, .3f); for (int i = 0; i < 7; i++) w.ell({-1.66f + .13f * (i % 3), .49f + .10f * (i / 5), 1.98f + .12f * (i / 3)}, {.075f, .075f, .075f}, H(0xff8c1a));
  // arch gate, tower and domes at the end
  V3 g = H(0xe8a878); for (int s = -1; s <= 1; s += 2) { w.box({s * 1.75f, 2.4f, 18}, {.62f, 2.4f, .7f}, g, PLASTER); w.ell({s * 1.75f, 5.05f, 18}, {.72f, .74f, .72f}, H(0xf6ead2), PLASTER); w.cyl({s * 1.75f, 5.95f, 18}, .05f, .30f, H(0xffc53d), METAL, .1f); }
  w.box({0, 4.25f, 18}, {1.75f, .55f, .55f}, g, PLASTER); w.box({0, 3.62f, 17.6f}, {1.2f, .06f, .1f}, H(0xf3e2c0)); w.cyl({0, 6.2f, 24}, 1.7f, 2.2f, H(0xf0d9b8), PLASTER); w.ell({0, 8.7f, 24}, {2.05f, 2.0f, 2.05f}, H(0xfaf0dc), PLASTER); w.cyl({0, 11.1f, 24}, .10f, .7f, H(0xffc53d), METAL, .1f);
  // bunting and marigold strings
  int fl[5] = {0xe2412f, 0xffc53d, 0x2f9fa8, 0xf47aa0, 0x6fae45};
  for (int r = 0; r < 5; r++) { float z = 1.9f + r * 2.3f, y0 = 3.05f + .25f * (r & 1), sag = .42f; const int N = 13; for (int i = 0; i < N; i++) { auto P = [&](float u) { float x = -2.1f + 4.2f * u; return V3{x, y0 - sag * 4 * u * (1 - u) + .25f * (r & 1 ? u : 1 - u), z + .05f * std::sin(t * 2 + u * 7 + r)}; };
      V3 a = P(i / (float)N), b = P((i + .86f) / N), m = (a + b) * .5f; float sw = std::sin(t * 3.4f + i * .8f + r * 2) * .10f; if (r == 1 || r == 3) { for (int j = 0; j < 3; j++) w.ell(P((i + j / 3.f) / N), {.062f, .058f, .062f}, H(j & 1 ? 0xffb21e : 0xff7a14), LEAF); } else w.tri(a, b, m + V3{sw * .5f, -.30f, sw}, H(fl[(i + r) % 5])); } }
  for (int i = 0; i < 3; i++) { float s = i & 1 ? 1 : -1, z = 1.1f + i * 1.9f, sw = std::sin(t * 1.7f + i) * .05f; V3 c{s * 1.38f + sw, 2.42f, z}; w.cyl(c + V3{0, .62f, 0}, .008f, .45f, H(0x3a2020)); w.ell(c, {.135f, .17f, .135f}, H((int[]){0xff9a2e, 0xf4577f, 0xffc53d}[i]), GLOW); w.cyl(c + V3{0, .17f, 0}, .06f, .025f, H(0x7a3f22)); w.cyl(c + V3{0, -.17f, 0}, .06f, .025f, H(0x7a3f22)); }
  w.done();
}

V3 sky(V3 d) {
  float y = max(d.y, 0.f); V3 c = mix(V3{1.05f, .74f, .46f}, V3{.17f, .47f, .66f}, smooth(-.02f, .62f, y)); float u = d.x / (y + .25f), v = d.z / (y + .25f);
  float cl = smooth(.50f, .60f, fbm(u * 1.3f + 4, v * 1.0f + 9, 11)); c = mix(c, V3{1.18f, .98f, .80f}, cl * .85f * smooth(.05f, .25f, y)); float s = max(dot(d, SUN), 0.f); return c + SUNC * (.10f * std::pow(s, 24.f));
}

// surface colour + painted ink edge (0..1). edge is also the glowing line of the "code" look
void surface(const Prim& q, const Hit& h, V3 P, V3 view, V3& col, float& edge, float& gloss) {
  col = q.col; edge = 0; gloss = 0; float lw = max(.0065f, h.t * .0017f), jit = 1;
  float a = 0, b = 0; // surface coordinates
  if (q.s == BOX) {
    V3 r{q.h.x - std::fabs(h.l.x), q.h.y - std::fabs(h.l.y), q.h.z - std::fabs(h.l.z)}; float e1, e2; if (r.x <= r.y && r.x <= r.z) { a = h.l.z; b = h.l.y; e1 = r.y; e2 = r.z; } else if (r.y <= r.z) { a = h.l.x; b = h.l.z; e1 = r.x; e2 = r.z; } else { a = h.l.x; b = h.l.y; e1 = r.x; e2 = r.y; }
    float e = min(e1, e2); if (min(q.h.x, min(q.h.y, q.h.z)) < 5) { edge = 1 - smooth(lw * .7f, lw * 1.3f, e); if (e > lw) col = mix(col, V3{1, .93f, .8f}, .28f * (1 - smooth(lw * 1.5f, lw * 4.f, e + .012f * noise(a * 22, b * 22, q.seed)))); }
  } else if (q.s != TRI) { float f = std::fabs(dot(h.n, view)); float w = clamp01(lw * 2.1f / max(min(q.h.x, q.h.y), .02f)); edge = 1 - smooth(w * .75f, w * 1.6f + .02f, f * f * (q.s == ELL ? 1.f : .9f)); a = std::atan2(h.l.z, h.l.x) * q.h.x; b = h.l.y; if (q.s == CYL && std::fabs(std::fabs(h.l.y) - q.h.y) < lw) edge = 1; }
  else { float e = min(h.l.x, min(h.l.y, h.l.z)); edge = 1 - smooth(.03f, .06f, e); }
  switch (q.m) {
    case PLASTER: { float n = fbm(a * 2.2f, b * 2.2f, q.seed), g = fbm(a * 14, b * 5, q.seed + 9); jit = .80f + .38f * n + .10f * g; float ch = smooth(.60f, .63f, fbm(a * 3.1f + 7, b * 3.1f, q.seed + 5)); if (q.h.y > 1) { float bk = ch; float bx = a / .22f + (int(std::floor(b / .085f)) & 1) * .5f; float m = min(min(fract(bx), 1 - fract(bx)) * .22f, min(fract(b / .085f), 1 - fract(b / .085f)) * .085f); V3 br = hex(0xb0563a) * (.75f + .5f * hash2((int)std::floor(bx), (int)std::floor(b / .085f), 4)); col = mix(col, mix(hex(0x7a4a38), br, smooth(.004f, .009f, m)), bk); } break; }
    case WOOD: { float pw = .13f, u = a / pw; float m = min(fract(u), 1 - fract(u)) * pw; float n = noise(a * 60, b * 5, q.seed); jit = (.80f + .30f * hash2((int)std::floor(u), q.seed)) * (.88f + .22f * n); if (q.s == BOX) edge = max(edge, .75f * (1 - smooth(.003f, .008f, m))); break; }
    case COBBLE: { float px = P.x + .02f * noise(P.x * 9, P.z * 9), pz = P.z + .02f * noise(P.x * 9, P.z * 9, 3), row = std::floor(pz / .30f), u = px / .42f + .5f * ((int)row & 1) + .2f * hash2((int)row, 1); float m = min(min(fract(u), 1 - fract(u)) * .42f, min(fract(pz / .30f), 1 - fract(pz / .30f)) * .30f); float hs = hash2((int)std::floor(u), (int)row, 8); col = mix(hex(0xc79a6b), hex(hs > .5f ? 0xd9b083 : 0xb58563), .7f) * (.86f + .26f * hs); col = col * (.88f + .24f * fbm(P.x * 7, P.z * 7)); float g = 1 - smooth(.010f, .020f, m); col = mix(col, hex(0x6b4436), g * .85f); if (g < .5f) col = col * (1 + .12f * (1 - smooth(.02f, .05f, m))); break; }
    case STRIPE: { col = (int)std::floor((h.l.z + 9.04f) / .2325f) & 1 ? hex(0xe2412f) : hex(0xfff2da); jit = .9f + .15f * noise(h.l.x * 6, h.l.z * 14); break; }
    case SIGN: if (h.n.x < -.5f) { int x = (int)((.5f - (h.l.z) / (2 * q.h.z)) * 512), y = (int)((.5f - h.l.y / (2 * q.h.y)) * 160); x = min(max(x, 0), 511); y = min(max(y, 0), 159); col = mix(col, q.col2, sign.empty() ? 0 : sign[y * 512 + x] / 255.f); float br = min(q.h.y - std::fabs(h.l.y), q.h.z - std::fabs(h.l.z)); if (br > .018f && br < .030f) col = q.col2; } break;
    case METAL: gloss = 1; break;
    case LEAF: jit = .72f + .56f * noise(h.l.x * 70, h.l.y * 70 + h.l.z * 50, q.seed); break;
    case GLOW: { float rib = std::fabs(fract((h.l.y / q.h.y) * 3.5f) - .5f); jit = 1.f + .35f * rib; break; }
    case CLOTH: jit = .92f + .12f * noise(P.x * 8, P.y * 8); break;
    default: break;
  }
  col = col * jit;
}

struct Frame {
  World w; Chacha ch; float t; V3 eye, fw, rt, up; float tanv, focus, lens, wave; std::vector<float> mask; V3 sr; // sun-facing billboard axis
  static const int MW = 200, MH = 420;
  V3 feet{0, 0, 0};
  bool shadow(V3 P, V3 d, float far = 1e9f) const { // chacha's silhouette also casts a shadow
    V3 n = norm(V3{d.x, 0, d.z}); float k = dot(n, d); if (k > 1e-3f) { float s = dot(n, feet - P) / k; if (s > .01f && s < far) { V3 q = P + d * s - feet; float u = dot(q, V3{-n.z, 0, n.x}); if (n.z > 0) u = -u; u = -u; int x = (int)((u + 1) / 2 * MW), y = (int)(q.y / 2.1f * MH); if (x >= 0 && x < MW && y >= 0 && y < MH && mask[y * MW + x] > .5f) return true; } }
    return w.trace({P, d}, far, true).id >= 0; }
  V3 code(V3 P, V3 n, float edge, float dist, V3 base) const { // the world as a blueprint
    auto line = [&](float v, float s) { float f = std::fabs(fract(v / s + .5f) - .5f) * s; return 1 - smooth(.004f + dist * .0007f, .010f + dist * .0016f, f); };
    float g = 0; if (std::fabs(n.y) > .5f) g = max(line(P.x, .25f), line(P.z, .25f)); else if (std::fabs(n.x) > .5f) g = max(line(P.y, .25f), line(P.z, .25f)); else g = max(line(P.x, .25f), line(P.y, .25f));
    float lum = dot(base, V3{.3f, .5f, .2f}); V3 c = V3{.008f, .022f, .055f} + V3{.012f, .05f, .085f} * lum; c = c + V3{.02f, .22f, .30f} * (g * .55f); c = c + V3{.10f, 1.25f, 1.15f} * (edge * std::exp(-dist * .045f)); return c * (1 / (1 + dist * .02f)); }
  V3 radiance(Ray r, Hit& h, Rng& g) const {
    h = w.trace(r); V3 P = r.o + r.d * h.t; float f = h.id < 0 ? 0 : 1 - std::exp(-max(h.t - 6, 0.f) * .020f); V3 S = sky(r.d);
    if (h.id < 0) { if (wave < 26) return S; float gx = std::fabs(fract(r.d.x * 9) - .5f), gy = std::fabs(fract(r.d.y * 9) - .5f); return V3{.008f, .022f, .055f} + V3{.01f, .10f, .14f} * (min(gx, gy) < .025f ? 1.f : 0.f); }
    const Prim& q = w.p[h.id]; V3 n = dot(h.n, r.d) > 0 ? h.n * -1 : h.n; V3 col; float edge, gloss; surface(q, h, P, r.d, col, edge, gloss);
    float R = len(P - V3{0, .9f, 0}) ; float near = wave - R;
    if (near > 0) { V3 c = code(P, n, edge, h.t, col); return c + V3{.5f, 2.6f, 2.2f} * std::exp(-near * 5.f); }
    V3 O = P + n * .002f; float ndl = dot(n, SUN); V3 L{0, 0, 0}; V3 sd = norm(SUN + V3{g.f() - .5f, g.f() - .5f, g.f() - .5f} * .045f);
    if (q.s == TRI) ndl = std::fabs(ndl) * .8f + .2f; if (ndl > 0 && !shadow(O, sd)) L = SUNC * ndl;
    // one bounce of soft light
    float a = g.f() * 2 * PI, z = g.f() * 2 - 1, k = std::sqrt(max(0.f, 1 - z * z)); V3 bd = norm(n + V3{k * std::cos(a), k * std::sin(a), z} * .999f); Hit b = w.trace({O, bd}); V3 I;
    if (b.id < 0) I = sky(bd) * 1.05f; else { const Prim& bq = w.p[b.id]; V3 bn = dot(b.n, bd) > 0 ? b.n * -1 : b.n, bp = O + bd * b.t + bn * .003f; float bl = dot(bn, SUN); V3 bc = bq.col; I = bc * V3{.26f, .25f, .30f}; if (bl > 0 && !shadow(bp, SUN)) I = I + bc * SUNC * (bl * .85f); if (bq.m == GLOW) I = I + bc * 1.5f; }
    if (std::fabs(n.y) > .9f && P.y < .05f) { V2 e{(P.x) / .42f, (P.z - .02f) / .20f}; I = I * (1 - .62f * std::exp(-dot(e, e))); }
    V3 c = col * (L + I); if (gloss > 0) { V3 rd = r.d - n * (2 * dot(r.d, n)); float s = max(dot(rd, SUN), 0.f); c = c + SUNC * (.9f * std::pow(s, 40.f)) + col * sky({rd.x, std::fabs(rd.y), rd.z}) * .55f; }
    if (q.m == GLOW) c = c * .8f + (col + V3{.05f, .04f, .03f}) * .55f; c = mix(c, V3{.050f, .018f, .022f}, edge * .86f); c = mix(c, V3{.92f, .72f, .56f}, f);
    if (near > -.35f) c = c + V3{.10f, .85f, .75f} * std::exp(near * 9.f); return c;
  }
};

// ---------- acting + camera ----------
Pose act(float t) {
  Pose p; p.t = t; auto on = [&](float at, float d) { return bounce((t - at) / d); }; auto e = [&](float at, float d) { return ease((t - at) / d); };
  int f = min(max((int)(t * FPS), 0), (int)mouthv.size() - 1); p.mouth = mouthv.empty() ? 0 : clamp01((mouthv[f] + mouthv[max(f - 1, 0)]) * .5f);
  float A = on(.22f, .42f), B = e(T_YE - .22f, .42f), Bn = on(T_NAKLI - .12f, .40f), C = e(T_SIRF - .30f, .38f), D = on(T_CODE - .10f, .46f); float br = std::sin(t * 2.6f);
  p.headY = .006f * br; p.wide = A * (1 - B) * .9f + D * .75f; p.brow = .15f + 1.0f * A * (1 - B * .8f) + .9f * Bn * (1 - C) + 1.1f * D; p.browAng = -.2f * A + 1.0f * Bn * (1 - C); p.browSkew = Bn * (1 - C) * .9f;
  p.smile = .25f - .35f * A * (1 - C) + 1.0f * C * .55f + .35f * D; p.pupX = .95f * ease((t - (T_YE - .34f)) / .20f) * (1 - ease((t - (T_NAKLI + .05f)) / .2f)) ; p.pupX += -.25f * Bn * (1 - C); p.pupY = .05f;
  p.turn = .95f * B * (1 - ease((t - T_NAKLI - .02f) / .34f)) - .30f * Bn * (1 - C); p.tilt = -.05f * A * (1 - B) + .10f * B * (1 - C) - .02f * br * .5f - .05f * D; p.lean = -.02f * A + .05f * B * (1 - C) + .02f * std::sin(t * 1.3f);
  for (float b : {1.05f, 2.92f, 4.55f}) p.lid = min(p.lid, clamp01(std::fabs(t - b - .06f) / .075f)); p.lid *= 1 - .22f * Bn * (1 - C); p.squash = .035f * (std::exp(-std::pow((t - .24f) / .06f, 2.f)) + std::exp(-std::pow((t - T_CODE + .10f) / .07f, 2.f)));
  auto lerp = [](V2 a, V2 b, float k) { return a + (b - a) * k; }; V2 cup{-.36f, .76f + .006f * br}; p.gripL = 3; p.handL = lerp(cup, {-.50f, .98f}, C); p.handL = lerp(p.handL, {-.565f, 1.20f}, D);
  V2 rest{.36f, .62f}; p.handR = lerp(rest, {.43f, 1.16f}, A); p.handR = lerp(p.handR, {.60f, 1.10f}, B); p.handR = lerp(p.handR, {.40f, 1.24f}, Bn); p.handR = lerp(p.handR, {.44f, .90f}, C); p.handR = lerp(p.handR, {.575f, 1.22f}, D);
  p.gripR = t < T_YE - .05f ? 1 : t < T_SIRF - .12f ? 2 : 1; p.angR = p.gripR == 2 ? .10f * std::sin(t * 9) * Bn * (1 - C) : .06f * std::sin(t * 11) * (A * (1 - B) + D); return p;
}

void prepare(Frame& F, float t) {
  F.t = t; street(F.w, t); F.ch.s = act(t); F.ch.ready(); F.wave = t < T_CODE ? 0 : .3f + 40 * std::pow((t - T_CODE) / 1.25f, 2.3f);
  static Track X{-.52f, .05f, {{-.3f, 1.9f, .74f, ease}, {1.55f, 2.0f, -.42f, ease}, {2.9f, 1.7f, .22f, ease}}}, Y{1.42f, 0, {{-.2f, 1.7f, -.22f, ease}, {1.5f, 1.7f, .24f, ease}, {2.75f, 1.5f, -.62f, ease}}}, Z{-1.75f, -.03f, {{.55f, 1.3f, -1.45f, ease}, {1.50f, 1.5f, .75f, ease}, {2.70f, 1.45f, -1.35f, ease}}},
      TY{1.30f, 0, {{.5f, 1.3f, -.20f, ease}, {1.5f, 1.5f, .10f, ease}, {2.7f, 1.45f, -.02f, ease}}}, TX{.0f, 0, {{.75f, 1.0f, .16f, ease}, {1.7f, 1.2f, -.13f, ease}, {2.8f, 1.f, -.03f, ease}}}, RL{-.05f, 0, {{0, 1.6f, .08f, ease}, {1.6f, 1.6f, -.07f, ease}, {2.9f, 1.4f, .045f, ease}}};
  float kick = t > T_CODE ? std::exp(-(t - T_CODE) * 7) * .016f * std::sin(t * 70) : 0; F.eye = {X(t), Y(t), Z(t)}; V3 at{TX(t) + kick, TY(t) + kick, 0}; F.fw = norm(at - F.eye); V3 r = norm(cross({0, 1, 0}, F.fw)), u = cross(F.fw, r); float a = RL(t); F.rt = r * std::cos(a) + u * std::sin(a); F.up = u * std::cos(a) - r * std::sin(a); F.tanv = std::tan(29.f * PI / 180); F.focus = dot(at - F.eye, F.fw) + .25f; F.lens = .013f;
  F.mask.assign(Frame::MW * Frame::MH, 0); for (int y = 0; y < Frame::MH; y++) for (int x = 0; x < Frame::MW; x++) F.mask[y * Frame::MW + x] = F.ch.draw({(x + .5f) / Frame::MW * 2 - 1, (y + .5f) / Frame::MH * 2.1f}, .01f).a;
}

template <class Fn> void parallel(int n, int th, Fn f) { std::atomic<int> i{0}; std::vector<std::thread> v; for (int k = 0; k < th; k++) v.emplace_back([&] { for (int j; (j = i++) < n;) f(j); }); for (auto& x : v) x.join(); }

struct Buf { int w, h; std::vector<V3> c; Buf(int W, int H) : w(W), h(H), c(W * H, V3{0, 0, 0}) {} V3& at(int x, int y) { return c[min(max(y, 0), h - 1) * w + min(max(x, 0), w - 1)]; }
  V3 cubic(float x, float y) { x -= .5f; y -= .5f; int ix = (int)std::floor(x), iy = (int)std::floor(y); float fx = x - ix, fy = y - iy; auto k = [](float t, float* o) { o[0] = ((-.5f * t + 1) * t - .5f) * t; o[1] = (1.5f * t - 2.5f) * t * t + 1; o[2] = ((-1.5f * t + 2) * t + .5f) * t; o[3] = (.5f * t - .5f) * t * t; }; float a[4], b[4]; k(fx, a); k(fy, b); V3 s{0, 0, 0}; for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) s = s + at(ix + i - 1, iy + j - 1) * (a[i] * b[j]); return {max(s.x, 0.f), max(s.y, 0.f), max(s.z, 0.f)}; } };

void render(Frame& F, int W, int H, float scale, int spp, int th, int fr, std::vector<unsigned char>& out) {
  int w = (int)(W * scale), h = (int)(H * scale); Buf bg(w, h), fg(w, h), wt(w, h); float asp = (float)W / H; V3 cn = norm(V3{F.eye.x, 0, F.eye.z}); // the billboard always faces the camera
  parallel(h, th, [&](int y) { for (int x = 0; x < w; x++) { Rng g{hashu(x * 9781 + y * 6271 + fr * 26699 + 1)}; V3 B{0, 0, 0}, Fg{0, 0, 0}; float wb = 0; float r0 = hash2(x, y, fr), r1 = hash2(x, y, fr + 500);
      for (int s = 0; s < spp; s++) { float u = fract(r0 + s * .7548777f), v = fract(r1 + s * .5698403f); float sx = ((x + u) / w * 2 - 1) * F.tanv * asp, sy = (1 - (y + v) / h * 2) * F.tanv; V3 d = F.fw + F.rt * sx + F.up * sy; float a = g.f() * 2 * PI, rr = std::sqrt(g.f()) * F.lens; V3 off = F.rt * (rr * std::cos(a)) + F.up * (rr * std::sin(a)); Ray r{F.eye + off, norm(d * F.focus - off)}; Hit hit; V3 c = F.radiance(r, hit, g);
        float m = max(c.x, max(c.y, c.z)); if (m > 5) c = c * (5 / m); float tc = dot(cn, F.feet - r.o) / dot(cn, r.d); if (hit.id >= 0 && hit.t < tc && r.o.y + r.d.y * hit.t > .02f) Fg = Fg + c; else { B = B + c; wb++; } }
      bg.at(x, y) = B * (1.f / spp); fg.at(x, y) = Fg * (1.f / spp); wt.at(x, y) = V3{wb / spp, 0, 0}; } });
  // small edge-keeping blur removes the ray-tracing grain
  for (Buf* b : {&bg, &fg}) { Buf src = *b; parallel(h, th, [&](int y) { for (int x = 0; x < w; x++) { V3 c0 = src.at(x, y), s{0, 0, 0}; float n = 0, l0 = dot(c0, V3{.3f, .5f, .2f}); for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { V3 c = src.at(x + i, y + j), d = c - c0; float k = std::exp(-(i * i + j * j) / 3.f - dot(d, d) / (.0009f + .045f * l0 * l0)); s = s + c * k; n += k; } b->at(x, y) = s * (1 / n); } }); }
  Buf im(W, H); V3 br = norm(cross({0, 1, 0}, cn * -1)); float in = smooth(T_CODE, T_CODE + .5f, F.t);
  parallel(H, th, [&](int y) { for (int x = 0; x < W; x++) { float sx = ((x + .5f) / W * 2 - 1) * F.tanv * asp, sy = (1 - (y + .5f) / H * 2) * F.tanv; V3 d = F.fw + F.rt * sx + F.up * sy; float t = dot(cn, F.feet - F.eye) / dot(cn, d); V3 P = F.eye + d * t - F.feet; float px = t * 2 * F.tanv / H * 1.15f; float X = (x + .5f) * scale, Y = (y + .5f) * scale;
      V3 c = bg.cubic(X, Y); Ink k = t > 0 ? F.ch.draw({dot(P, br), P.y}, px) : Ink{};
      if (k.a > 0) { float side = dot(P, br); V3 L = mix(V3{1.30f, 1.16f, .98f}, V3{.86f, .80f, .86f}, smooth(-.35f, .5f, side)); L = L * mixf(.80f, 1.04f, smooth(0, 1.1f, P.y)); L = mix(L, V3{.92f, 1.10f, 1.16f}, in); float e = clamp01(wt.cubic(X, Y).x); c = c * (1 - k.a) + k.c * L * (k.a * e); }
      { V2 s{dot(P, br) - F.ch.s.handL.x, P.y - F.ch.s.handL.y - .17f}; if (s.y > 0 && s.y < .55f && std::fabs(s.x) < .2f) { float wv = .035f * std::sin(s.y * 16 - F.t * 6) * s.y * 3; float a = std::exp(-std::pow((s.x - wv) / (.014f + s.y * .05f), 2.f)) * smooth(0, .06f, s.y) * (1 - smooth(.18f, .55f, s.y)) * (.4f + .6f * noise(s.x * 18, s.y * 9 - F.t * 3)); c = mix(c, V3{1.1f, 1.05f, 1.f}, a * .55f); } } // chai steam
      im.at(x, y) = c + fg.cubic(X, Y); } });
  // bloom
  int bw = W / 6, bh = H / 6; Buf bl(bw, bh), tmp(bw, bh); parallel(bh, th, [&](int y) { for (int x = 0; x < bw; x++) { V3 s{0, 0, 0}; for (int j = 0; j < 6; j++) for (int i = 0; i < 6; i++) { V3 c = im.at(x * 6 + i, y * 6 + j); float l = max(c.x, max(c.y, c.z)); s = s + c * (smooth(.95f, 2.4f, l) / 36); } bl.at(x, y) = s; } });
  float sg = H / 1920.f * 7; int R = max(1, (int)(sg * 2.5f)); for (int pass = 0; pass < 2; pass++) { Buf& a = pass ? tmp : bl; Buf& b = pass ? bl : tmp; parallel(bh, th, [&](int y) { for (int x = 0; x < bw; x++) { V3 s{0, 0, 0}; float n = 0; for (int i = -R; i <= R; i++) { float k = std::exp(-i * i / (2 * sg * sg)); s = s + (pass ? a.at(x, y + i) : a.at(x + i, y)) * k; n += k; } b.at(x, y) = s * (1 / n); } }); }
  out.resize(W * H * 3); parallel(H, th, [&](int y) { for (int x = 0; x < W; x++) { V3 c = im.at(x, y) + bl.cubic((x + .5f) / 6, (y + .5f) / 6) * .42f; float vx = (x + .5f) / W - .5f, vy = (y + .5f) / H - .5f; c = c * (.90f * (1 - .55f * (vx * vx + vy * vy * .9f))); float gr = (hash2(x, y, fr + 77) - .5f) * .012f;
      auto tone = [&](float v) { v = v * (1 + v * .10f) / (1 + v * .38f); v = std::pow(clamp01(v * 1.12f), 1 / 2.2f); v = mixf(v, v * v * (3 - 2 * v), .32f); return (unsigned char)(clamp01(v + gr) * 255 + .5f); }; unsigned char* o = &out[(y * W + x) * 3]; float l = dot(c, V3{.25f, .6f, .15f}); c = mix(V3{l, l, l}, c, 1.12f); o[0] = tone(max(c.x, 0.f)); o[1] = tone(max(c.y, 0.f)); o[2] = tone(max(c.z, 0.f)); } });
}

int main(int n, char** v) {
  if (n < 9) { fprintf(stderr, "film ASSETDIR first last width height scale spp threads [step]\n"); return 1; }
  std::string A = v[1]; { std::ifstream f(A + "/sign.pgm", std::ios::binary); std::string a; int x = 0, y = 0, m = 0; f >> a >> x >> y >> m; f.get(); if (x == 512 && y == 160) { sign.resize(512 * 160); f.read((char*)sign.data(), sign.size()); } } { std::ifstream f(A + "/mouth.txt"); float x; while (f >> x) mouthv.push_back(x); }
#ifdef _WIN32
  _setmode(_fileno(stdout), _O_BINARY);
#endif
  int a = atoi(v[2]), b = atoi(v[3]), W = atoi(v[4]), H = atoi(v[5]), spp = atoi(v[7]), th = atoi(v[8]), st = n > 9 ? atoi(v[9]) : 1; float sc = (float)atof(v[6]); std::vector<unsigned char> px;
  for (int f = a; f <= b; f += st) { Frame F; prepare(F, f / FPS); render(F, W, H, sc, spp, th, f, px); fwrite(px.data(), 1, px.size(), stdout); fflush(stdout); fprintf(stderr, "frame %d\n", f); }
}
