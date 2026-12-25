// chacha.hpp - "Chai Chacha": our own 2D character, drawn with distance functions (sharp at any size).
// Units: metres, feet at (0,0), about 1.85 tall. Light comes from the upper left.
#pragma once
#include "core.hpp"

struct Pose {
  float turn = 0, tilt = 0, headY = 0, lean = 0, squash = 0;   // turn: -1 looks left .. +1 looks right
  float pupX = 0, pupY = 0, lid = 1, wide = 0;                 // eyes: lid 1 open, 0 closed
  float brow = 0, browAng = 0, browSkew = 0, mouth = 0, smile = .4f;
  V2 handL{-.40f, .70f}, handR{.40f, .70f};                    // screen left / right
  int gripL = 0, gripR = 0;                                    // 0 fist, 1 open palm, 2 pointing, 3 holds chai glass
  float angL = 0, angR = 0, t = 0;
};

struct Ink { V3 c{0, 0, 0}; float a = 0; void over(V3 k, float al) { al = clamp01(al); c = c * (1 - al) + k * al; a = a + (1 - a) * al; } };

inline float sdEll(V2 p, float a, float b) { float k0 = len(V2{p.x / a, p.y / b}), k1 = len(V2{p.x / (a * a), p.y / (b * b)}); return k1 < 1e-6f ? -min(a, b) : k0 * (k0 - 1) / k1; }
inline float sdBox(V2 p, float w, float h, float r) { V2 q{std::fabs(p.x) - w + r, std::fabs(p.y) - h + r}; return len(V2{max(q.x, 0.f), max(q.y, 0.f)}) + min(max(q.x, q.y), 0.f) - r; }
inline float sdCap(V2 p, V2 a, V2 b, float ra, float rb) { V2 pa = p - a, ba = b - a; float h = clamp01(dot(pa, ba) / max(dot(ba, ba), 1e-9f)); return len(pa - ba * h) - mixf(ra, rb, h); }
inline float smin(float a, float b, float k) { float h = max(k - std::fabs(a - b), 0.f) / k; return min(a, b) - h * h * k * .25f; }
struct Curve { V2 p[13]; float r[13]; int n = 0; V2 lo{9, 9}, hi{-9, -9};
  Curve() {}
  Curve(V2 a, V2 b, V2 c, float r0, float r1, float r2) { n = 13; for (int i = 0; i < 13; i++) { float t = i / 12.f, u = 1 - t; p[i] = a * (u * u) + b * (2 * u * t) + c * (t * t); r[i] = t < .5f ? mixf(r0, r1, smooth(0, 1, t * 2)) : mixf(r1, r2, smooth(0, 1, t * 2 - 1)); lo = {min(lo.x, p[i].x), min(lo.y, p[i].y)}; hi = {max(hi.x, p[i].x), max(hi.y, p[i].y)}; } }
  float operator()(V2 q) const { float bx = max(max(lo.x - q.x, q.x - hi.x), max(lo.y - q.y, q.y - hi.y)); if (bx > .16f) return bx - .1f; float d = 9; for (int i = 0; i + 1 < n; i++) d = min(d, sdCap(q, p[i], p[i + 1], r[i], r[i + 1])); return d; } };

struct Chacha {
  Pose s; V3 INK = hex(0x2b1218), SKIN = hex(0xc4814f), KURTA = hex(0x1597a5), PAGDI = hex(0xff7a1a), WHITE = hex(0xfff6e4), VEST = hex(0x8c2347), GOLD = hex(0xffc53d);
  V2 shL, shR, elL, elR; Curve tail, folds[6], armL, armR;
  static V2 elbow(V2 a, V2 b, float l, float side) { V2 d = b - a; float D = min(len(d), 2 * l * .999f); V2 m = (a + b) * .5f; float h = std::sqrt(max(l * l - D * D / 4, 0.f)); V2 n = V2{-d.y, d.x} * (1 / max(len(d), 1e-5f)); return m + n * (h * side); }
  void ready() {
    float L = s.lean; shL = {-.185f + L * .8f, .93f}; shR = {.185f + L * .8f, .93f};
    elL = elbow(shL, s.handL, max(.17f, len(s.handL - shL) * .57f), -1); elR = elbow(shR, s.handR, max(.17f, len(s.handR - shR) * .57f), 1); // rubber-hose arms
    auto ctl = [](V2 a, V2 e, V2 b) { return e * 1.35f - (a + b) * .175f; };
    armL = Curve(shL, ctl(shL, elL, s.handL), s.handL, .088f, .078f, .07f); armR = Curve(shR, ctl(shR, elR, s.handR), s.handR, .088f, .078f, .07f);
    float w = std::sin(s.t * 3.1f) * .03f; tail = Curve({.20f, .02f}, {.40f + w, -.02f}, {.36f + w * 2.4f, -.33f + std::cos(s.t * 2.7f) * .02f}, .05f, .07f, .085f);
    for (int i = 0; i < 6; i++) { float k = (i - 2.5f) / 2.5f, tx = s.turn * .06f; folds[i] = Curve({-.30f + tx * .3f, .05f + k * .035f}, {tx + k * .10f, .19f + k * .11f}, {.30f + tx * .3f, .02f + k * .05f}, .002f, .0055f, .002f); }
  }
  // one inked part: outline, base colour, shade away from the light, light edge towards it
  template <class F> void part(Ink& k, V2 p, float px, F f, V3 col, float line = .017f, float sh = .055f, float hi = .02f) const {
    float d = f(p); if (d > line + px) return; k.over(INK, .5f - (d - line) / px); if (d > px) return; float cv = clamp01(.5f - d / px); V3 c = col;
    float e = max(px, .006f);
    if (sh > 0) { float q = f(p + V2{.80f, -.60f} * sh); c = mix(c, col * V3{.60f, .50f, .66f}, clamp01(.5f + q / e)); }
    if (hi > 0) { float q = f(p + V2{-.80f, .60f} * hi); c = mix(c, mix(col * 1.25f, V3{1, .88f, .62f}, .38f), clamp01(.5f + q / e) * .9f); }
    k.over(c, cv);
  }
  void hand(Ink& k, V2 p, float px, V2 h, V2 el, int grip, float ang, float side) const {
    V2 q = p - h; if (len(q) > .30f) return; V2 dir = h - el; q = rot(q, -(std::atan2(dir.y, dir.x) - PI / 2) * (grip == 1 ? .35f : 1) - ang); q.x *= side; // fingers point to +y, thumb to -x
    if (grip == 3) { // steel-rimmed glass of chai, always upright
      V2 g = p - h - V2{0, .06f}; auto glass = [](V2 v) { return sdBox({v.x * (1 - v.y * .9f), v.y}, .052f, .085f, .014f); };
      part(k, g, px, glass, hex(0xb5652b), .013f, .03f, .014f); float d = glass(g); if (d < 0) { k.over(hex(0xf3dcc0), clamp01(.5f - (.052f - g.y) / px) * .95f); k.over(V3{1, .95f, .85f}, clamp01(.5f - (std::fabs(g.x + .028f) - .005f) / px) * .6f); }
      for (int i = 0; i < 3; i++) part(k, p - h, px, [&](V2 v) { return sdCap(v, {-.055f * side, .045f - i * .036f}, {.045f * side, .05f - i * .036f}, .021f, .019f); }, SKIN, .010f, .012f, .006f);
      return;
    }
    if (grip == 1) { const float a[4] = {.34f, .10f, -.13f, -.38f}, l[4] = {.125f, .145f, .138f, .11f}; for (int i = 0; i < 4; i++) { V2 b{(1.5f - i) * -.029f, .045f}, e = b + rot({0, l[i]}, a[i]); part(k, q, px, [&](V2 v) { return sdCap(v, b, e, .021f, .018f); }, SKIN, .012f, .012f, .006f); } }
    if (grip == 2) part(k, q, px, [&](V2 v) { return sdCap(v, {-.02f, .04f}, {-.012f, .19f}, .023f, .018f); }, SKIN, .012f, .012f, .006f);
    part(k, q, px, [&](V2 v) { return sdCap(v, {-.045f, .0f}, grip == 0 ? V2{-.02f, .07f} : V2{-.105f, .07f}, .025f, .019f); }, SKIN, .012f, .012f, .006f);
    part(k, q, px, [&](V2 v) { return sdBox(v - V2{0, .028f}, .062f, .06f, .035f); }, SKIN, .012f, .02f, .01f);
    if (grip != 1) for (int i = 0; i < 3; i++) k.over(INK, clamp01(.5f - (sdCap(q, {-.022f + i * .026f, .035f}, {-.022f + i * .026f, .068f}, .003f, .002f)) / px) * .8f);
    else k.over(INK, clamp01(.5f - (sdCap(q, {-.035f, .02f}, {.03f, .035f}, .003f, .002f)) / px) * .6f);
  }
  void arm(Ink& k, V2 p, float px, const Curve& a, V2 h, V2 el) const {
    part(k, p, px, [&](V2 v) { return sdCap(v, a.p[10], h, .043f, .04f); }, SKIN, .014f, .025f, 0);
    part(k, p, px, [&](V2 v) { float d = 9; V2 q = v; for (int i = 0; i < 10; i++) d = min(d, sdCap(q, a.p[i], a.p[i + 1], a.r[i], a.r[i + 1])); return d; }, KURTA, .016f, .045f, .018f);
    V2 c = a.p[10], t = a.p[10] - a.p[8]; t = t * (1 / max(len(t), 1e-5f)); V2 n{-t.y, t.x}; part(k, p, px, [&](V2 v) { return sdCap(v, c - n * .062f, c + n * .062f, .019f, .019f); }, GOLD, .010f, .012f, 0);
  }
  Ink draw(V2 p, float px) const {
    Ink k; if (p.y < -.04f || p.y > 2.15f || std::fabs(p.x) > .95f) return k;
    p.y /= 1 - s.squash; p.x *= 1 - s.squash * .6f; float ln = s.lean * smooth(.1f, 1.f, p.y); V2 b{p.x - ln, p.y};
    if (p.y < .62f) for (float sd : {-1.f, 1.f}) { // legs and curled juttis
      part(k, p, px, [&](V2 v) { v.x -= sd * .115f; float sole = max(sdEll(v - V2{sd * .045f, .035f}, .125f, .062f), -v.y + .002f); return smin(sole, sdCap(v, {sd * .13f, .05f}, {sd * .175f, .10f}, .026f, .010f), .03f); }, hex(0xa8321f), .015f, .03f, .012f);
      part(k, p, px, [&](V2 v) { return sdCap(v, {sd * .10f, .50f}, {sd * .118f, .12f}, .105f, .072f); }, WHITE, .015f, .05f, .0f);
      for (int i = 0; i < 3; i++) k.over(INK, clamp01(.5f - sdCap(p, {sd * .118f - .055f, .13f + i * .028f}, {sd * .118f + .035f, .122f + i * .028f}, .001f, .003f) / px) * .45f);
    }
    if (p.y < 1.1f) { // kurta, vest, buttons
      auto body = [&](V2 v) { float d = smin(sdCap(v, {0, .86f}, {0, .56f}, .205f, .262f), sdBox(v - V2{0, .47f}, .272f, .13f, .03f), .06f); return max(d, .345f + .018f * std::cos(v.x * 11) - v.y); };
      part(k, b, px, body, KURTA, .018f, .085f, .024f); float bd = body(b);
      if (bd < 0) {
        k.over(GOLD, clamp01(.5f - (std::fabs(b.y - .385f - .018f * std::cos(b.x * 11)) - .009f) / px));
        k.over(INK, clamp01(.5f - (sdCap(b, {.13f, .37f}, {.10f, .53f}, .002f, .001f)) / px) * .6f);
        auto vest = [&](V2 v) { float o = .055f + max(v.y - .70f, 0.f) * .42f - max(.62f - v.y, 0.f) * -.25f; return max(max(body(v) + .001f, .50f + .02f * std::fabs(v.x) * 6 - v.y), o - std::fabs(v.x)); };
        part(k, b, px, vest, VEST, .010f, .06f, .012f);
        for (int i = 0; i < 4; i++) part(k, b, px, [&](V2 v) { return len(v - V2{0, .60f + i * .078f}) - .0125f; }, GOLD, .006f, .006f, 0);
        for (float sd : {-1.f, 1.f}) part(k, b, px, [&](V2 v) { return sdBox(v - V2{sd * .165f, .635f}, .04f, .007f, .004f); }, GOLD, .005f, 0, 0);
      }
    }
    arm(k, p, px, armL, s.handL, elL); arm(k, p, px, armR, s.handR, elR);
    head(k, p, px, ln);
    hand(k, p, px, s.handL, elL, s.gripL, s.angL, -1); hand(k, p, px, s.handR, elR, s.gripR, s.angR, 1);
    return k;
  }
  void head(Ink& k, V2 p, float px, float ln) const {
    if (p.y < .85f) return; V2 nk{s.lean * 1.05f, 1.0f}; V2 h = rot(p - nk, -s.tilt) - V2{0, .235f + s.headY}; float T = s.turn; // face centre = origin
    part(k, p, px, [&](V2 v) { return sdCap(v, {nk.x, 1.10f}, {nk.x * .9f, .98f}, .075f, .085f); }, SKIN * .8f, .015f, .03f, 0);
    part(k, h - V2{T * -.03f, .22f}, px, [&](V2 v) { return tail(v); }, PAGDI, .016f, .035f, .016f);
    for (float sd : {-1.f, 1.f}) { float vis = 1 - max(0.f, sd * T) * .9f; V2 e{sd * (.262f - .05f * std::fabs(T)) - T * .055f, -.01f}; if (vis > .25f) { part(k, h, px, [&](V2 v) { return sdEll(v - e, .052f * vis, .072f); }, SKIN, .015f, .02f, .0f); part(k, h, px, [&](V2 v) { return len(v - e - V2{sd * .008f, -.085f}) - .017f; }, GOLD, .008f, .008f, .005f); } }
    auto face = [&](V2 v) { return smin(sdEll(v - V2{0, .04f}, .255f, .23f), sdBox(v - V2{T * .012f, -.10f}, .205f, .125f, .10f), .08f); };
    part(k, h, px, face, SKIN, .019f, .06f, .022f); float fd = face(h); float X = T * .115f; // features slide with the turn
    auto fx = [&](float x) { return X + x * (1 - .22f * std::fabs(T) - (x * T > 0 ? .10f * std::fabs(T) : 0)); };
    if (fd < 0) {
      for (float sd : {-1.f, 1.f}) k.over(hex(0xe2603f), .34f * (1 - smooth(.5f, 1.f, len(V2{(h.x - fx(sd * .155f)) / .062f, (h.y + .065f) / .042f}))));
      // mouth under the moustache
      float mo = s.mouth, mw = .072f + .030f * s.smile; V2 mc{fx(0), -.158f - mo * .018f};
      auto mth = [&](V2 v) { v = v - mc; v.y -= s.smile * v.x * v.x * 4.5f - .010f; return sdEll(v, mw, .010f + mo * .050f); };
      if (mo > .04f) { part(k, h, px, mth, hex(0x5a1018), .009f, 0, 0); float d = mth(h); if (d < 0) { k.over(hex(0xe2564e), clamp01(.5f - sdEll(h - mc - V2{0, -.045f * mo - .012f}, mw * .62f, .030f) / px)); k.over(WHITE, clamp01(.5f - (mc.y + mo * .026f - h.y) / px)); } }
      else { Curve c({mc.x - mw, mc.y + .012f * s.smile}, {mc.x, mc.y - .03f * s.smile}, {mc.x + mw, mc.y + .012f * s.smile}, .003f, .006f, .003f); k.over(INK, clamp01(.5f - c(h) / px)); }
    }
    for (float sd : {-1.f, 1.f}) { // eyes
      float r = 1 + s.wide * .22f, asp = 1 - .22f * max(0.f, sd * T); V2 e{fx(sd * .098f), .034f}; auto eye = [&](V2 v) { return sdEll(v - e, .066f * r * asp, .079f * r); };
      part(k, h, px, eye, WHITE, .013f, .022f, 0); float d = eye(h);
      if (d < 0) {
        V2 c = e + V2{s.pupX * .032f, s.pupY * .034f}; float pr = .036f - s.wide * .007f; k.over(hex(0x5b2a12), clamp01(.5f - (len(h - c) - pr) / px)); k.over(hex(0x120608), clamp01(.5f - (len(h - c) - pr * .62f) / px));
        k.over({1, 1, 1}, clamp01(.5f - (len(h - c - V2{-.012f, .015f}) - .0105f) / px));
        float top = e.y + .079f * r * (2.1f * s.lid - 1.0f) + .10f * s.smile * 0; float ld = top - h.y - 1.6f * (h.x - e.x) * (h.x - e.x); // eyelid slides down
        k.over(INK, clamp01(.5f + (-ld + .008f) / px)); k.over(SKIN * .82f, clamp01(.5f + (-ld - .003f) / px));
      }
    }
    for (float sd : {-1.f, 1.f}) { // eyebrows do most of the acting
      float y = .140f + s.brow * .024f + sd * s.browSkew * .028f; V2 a{fx(sd * .035f), y - s.browAng * .034f}, c{fx(sd * .178f), y - .012f + s.browAng * .012f}; Curve w(a, {(a.x + c.x) / 2, max(a.y, c.y) + .030f}, c, .020f, .023f, .007f);
      part(k, h, px, [&](V2 v) { return w(v); }, hex(0x33201f), .007f, .0f, .007f);
    }
    { // pagdi
      V2 q = h - V2{T * -.012f, .243f}; auto cap = [&](V2 v) { return max(smin(sdEll(v - V2{0, .085f}, .318f, .150f), sdEll(v - V2{-.05f, .165f}, .225f, .125f), .05f), -.035f + v.x * v.x * .9f * -1 - v.y + .004f); };
      for (int i = 0; i < 5; i++) { // turra: a pleated cloth fan on top
        float a = -.95f + i * .36f + std::sin(s.t * 3.1f + i * .5f) * .025f; V2 b0{.07f, .20f}, e = b0 + rot({0, .185f - .012f * std::fabs(i - 2.f)}, -a - .25f);
        part(k, q, px, [&](V2 v) { return max(sdCap(v, b0, e, .012f, .050f), dot(v - e, (e - b0) * (1 / .18f)) - .022f); }, i & 1 ? GOLD : PAGDI, .012f, .014f, .008f); }
      part(k, q, px, cap, PAGDI, .019f, .07f, .024f);
      if (cap(q) < 0) for (auto& f : folds) k.over(hex(0x8f2f0a), clamp01(.5f - f(q) / px));
      V2 g{T * .13f, .075f}; part(k, q, px, [&](V2 v) { return sdEll(v - g, .034f, .042f); }, GOLD, .010f, .014f, .008f); part(k, q, px, [&](V2 v) { return sdEll(v - g, .015f, .020f); }, hex(0xd11f3f), .005f, .008f, .004f);
    }
    { // moustache (big, curls up) + nose
      float lift = s.smile * .030f + s.mouth * -.004f; V2 c{fx(0) + T * .02f, -.098f};
      for (float sd : {-1.f, 1.f}) { float f = 1 - .22f * max(0.f, sd * T); Curve m(c + V2{sd * .004f, 0}, c + V2{sd * .135f * f, -.062f}, c + V2{sd * .212f * f, .030f + lift}, .024f, .036f, .009f); Curve u(c + V2{sd * .212f * f, .030f + lift}, c + V2{sd * .240f * f, .075f + lift}, c + V2{sd * .188f * f, .082f + lift}, .009f, .010f, .006f);
        part(k, h, px, [&](V2 v) { return min(m(v), u(v)); }, hex(0x3a2522), .009f, .0f, .009f); }
      V2 n{fx(0) + T * .045f, -.035f}; part(k, h, px, [&](V2 v) { return smin(sdEll(v - n, .050f, .043f), sdCap(v, n + V2{-T * .012f, .055f}, n, .016f, .03f), .04f); }, SKIN * V3{1.08f, .92f, .86f}, .012f, .022f, .012f);
      k.over({1, .93f, .8f}, clamp01(.5f - sdEll(h - n - V2{-.017f, .016f}, .011f, .008f) / px) * .8f);
    }
  }
};
