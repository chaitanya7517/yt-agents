// core.hpp - vectors, noise, easing, ray-traced 3D world (boxes, cylinders, ellipsoids, triangles + BVH)
#pragma once
#include <algorithm>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <functional>
#include <vector>
using std::max; using std::min;
const float PI = 3.14159265f;

struct V2 { float x, y; };
inline V2 operator+(V2 a, V2 b) { return {a.x + b.x, a.y + b.y}; }
inline V2 operator-(V2 a, V2 b) { return {a.x - b.x, a.y - b.y}; }
inline V2 operator*(V2 a, float s) { return {a.x * s, a.y * s}; }
inline float dot(V2 a, V2 b) { return a.x * b.x + a.y * b.y; }
inline float len(V2 a) { return std::sqrt(dot(a, a)); }
inline V2 rot(V2 p, float a) { float c = std::cos(a), s = std::sin(a); return {c * p.x - s * p.y, s * p.x + c * p.y}; }

struct V3 { float x, y, z; };
inline V3 operator+(V3 a, V3 b) { return {a.x + b.x, a.y + b.y, a.z + b.z}; }
inline V3 operator-(V3 a, V3 b) { return {a.x - b.x, a.y - b.y, a.z - b.z}; }
inline V3 operator*(V3 a, V3 b) { return {a.x * b.x, a.y * b.y, a.z * b.z}; }
inline V3 operator*(V3 a, float s) { return {a.x * s, a.y * s, a.z * s}; }
inline float dot(V3 a, V3 b) { return a.x * b.x + a.y * b.y + a.z * b.z; }
inline V3 cross(V3 a, V3 b) { return {a.y * b.z - a.z * b.y, a.z * b.x - a.x * b.z, a.x * b.y - a.y * b.x}; }
inline float len(V3 a) { return std::sqrt(dot(a, a)); }
inline V3 norm(V3 a) { return a * (1.f / max(len(a), 1e-9f)); }
inline V3 mix(V3 a, V3 b, float t) { return a * (1 - t) + b * t; }
inline float mixf(float a, float b, float t) { return a + (b - a) * t; }
inline float clamp01(float x) { return x < 0 ? 0 : x > 1 ? 1 : x; }
inline float smooth(float a, float b, float x) { x = clamp01((x - a) / (b - a)); return x * x * (3 - 2 * x); }
inline float fract(float x) { return x - std::floor(x); }
// sRGB hex -> linear
inline V3 hex(int h) { auto f = [](int c) { return std::pow(c / 255.f, 2.2f); }; return {f(h >> 16 & 255), f(h >> 8 & 255), f(h & 255)}; }

inline uint32_t hashu(uint32_t x) { x ^= x >> 16; x *= 0x7feb352d; x ^= x >> 15; x *= 0x846ca68b; x ^= x >> 16; return x; }
inline float hash2(int x, int y, int s = 0) { return (hashu(x * 73856093 ^ y * 19349663 ^ s * 83492791) >> 8) / 16777216.f; }
inline float noise(float x, float y, int s = 0) {
  int ix = (int)std::floor(x), iy = (int)std::floor(y); float fx = x - ix, fy = y - iy;
  fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy);
  return mixf(mixf(hash2(ix, iy, s), hash2(ix + 1, iy, s), fx), mixf(hash2(ix, iy + 1, s), hash2(ix + 1, iy + 1, s), fx), fy);
}
inline float fbm(float x, float y, int s = 0) { float v = 0, a = .5f; for (int i = 0; i < 4; i++) { v += a * noise(x, y, s + i); x *= 2.03f; y *= 2.03f; a *= .5f; } return v; }
struct Rng { uint32_t s; float f() { s = s * 747796405u + 2891336453u; uint32_t w = ((s >> ((s >> 28) + 4)) ^ s) * 277803737u; w = (w >> 22) ^ w; return (w >> 8) / 16777216.f; } };

// ---- motion: slow start, long brake; camera adds overlapping moves so that it never stops ----
inline float ease(float x) { x = clamp01(x); return x < .5f ? 8 * x * x * x * x : 1 - std::pow(-2 * x + 2, 4) / 2; }
inline float brake(float x) { x = clamp01(x); return 1 - std::pow(1 - x, 4); }
inline float bounce(float x, float over = .14f) {
  if (x <= 0) return 0; if (x >= 1) return 1; const float c = .38f;
  if (x < c) { float u = x / c; return (1 + over) * u * u * (3 - 2 * u); }
  float u = (x - c) / (1 - c); return 1 + over * std::cos(u * PI * 2.5f) * std::pow(1 - u, 2.2f);
}
struct Move { float when, dur, by; float (*f)(float); };
struct Track { float start, drift; std::vector<Move> m;
  float operator()(float t) const { float v = start + drift * t; for (auto& k : m) v += k.by * k.f((t - k.when) / k.dur); return v; } };

// ---- 3D primitives ----
enum Shape { BOX, CYL, ELL, TRI };
enum Mat { PLAIN, PLASTER, WOOD, COBBLE, STRIPE, SIGN, METAL, GLOW, CLOTH, LEAF };
struct Prim { Shape s; V3 c, ax, ay, az, h; Mat m; V3 col, col2; int seed; float taper; V3 lo, hi; };
struct Hit { float t = 1e9f; int id = -1; V3 n, l; };
struct Ray { V3 o, d; };

struct World {
  std::vector<Prim> p; std::vector<int> ord; struct Node { V3 lo, hi; int a, b, n; }; std::vector<Node> nd;
  static void basis(Prim& q, float yaw, float pitch, float roll) {
    auto R = [&](V3 v) { V2 a = rot({v.x, v.y}, roll); v = {a.x, a.y, v.z}; V2 b = rot({v.y, v.z}, pitch); v = {v.x, b.x, b.y}; V2 c = rot({v.x, v.z}, yaw); return V3{c.x, v.y, c.y}; };
    q.ax = R({1, 0, 0}); q.ay = R({0, 1, 0}); q.az = R({0, 0, 1});
  }
  int add(Shape s, V3 c, V3 h, V3 col, Mat m = PLAIN, float yaw = 0, float pitch = 0, float roll = 0) {
    Prim q{}; q.s = s; q.c = c; q.h = h; q.m = m; q.col = col; q.col2 = col * .5f; q.seed = (int)p.size(); q.taper = 1; basis(q, yaw, pitch, roll);
    V3 e{std::fabs(q.ax.x) * h.x + std::fabs(q.ay.x) * h.y + std::fabs(q.az.x) * h.z, std::fabs(q.ax.y) * h.x + std::fabs(q.ay.y) * h.y + std::fabs(q.az.y) * h.z, std::fabs(q.ax.z) * h.x + std::fabs(q.ay.z) * h.y + std::fabs(q.az.z) * h.z};
    q.lo = c - e; q.hi = c + e; p.push_back(q); return (int)p.size() - 1;
  }
  int box(V3 c, V3 h, V3 col, Mat m = PLAIN, float yaw = 0, float pitch = 0, float roll = 0) { return add(BOX, c, h, col, m, yaw, pitch, roll); }
  int cyl(V3 c, float r, float hh, V3 col, Mat m = PLAIN, float taper = 1, float yaw = 0, float pitch = 0, float roll = 0) { int i = add(CYL, c, {r, hh, r}, col, m, yaw, pitch, roll); p[i].taper = taper; return i; }
  int ell(V3 c, V3 h, V3 col, Mat m = PLAIN, float yaw = 0, float pitch = 0, float roll = 0) { return add(ELL, c, h, col, m, yaw, pitch, roll); }
  int tri(V3 a, V3 b, V3 c, V3 col) {
    Prim q{}; q.s = TRI; q.c = a; q.ax = b - a; q.ay = c - a; q.az = norm(cross(q.ax, q.ay)); q.m = CLOTH; q.col = col; q.seed = (int)p.size();
    q.lo = {min(a.x, min(b.x, c.x)) - 1e-3f, min(a.y, min(b.y, c.y)) - 1e-3f, min(a.z, min(b.z, c.z)) - 1e-3f}; q.hi = {max(a.x, max(b.x, c.x)) + 1e-3f, max(a.y, max(b.y, c.y)) + 1e-3f, max(a.z, max(b.z, c.z)) + 1e-3f};
    p.push_back(q); return (int)p.size() - 1;
  }
  int build(int lo, int hi) {
    Node n{{1e9f, 1e9f, 1e9f}, {-1e9f, -1e9f, -1e9f}, lo, 0, hi - lo};
    for (int i = lo; i < hi; i++) { auto& q = p[ord[i]]; n.lo = {min(n.lo.x, q.lo.x), min(n.lo.y, q.lo.y), min(n.lo.z, q.lo.z)}; n.hi = {max(n.hi.x, q.hi.x), max(n.hi.y, q.hi.y), max(n.hi.z, q.hi.z)}; }
    int me = (int)nd.size(); nd.push_back(n); if (hi - lo <= 3) return me;
    V3 e = n.hi - n.lo; int ax = e.x > e.y && e.x > e.z ? 0 : e.y > e.z ? 1 : 2; int mid = (lo + hi) / 2;
    auto key = [&](int i) { auto& q = p[i]; return ax == 0 ? q.lo.x + q.hi.x : ax == 1 ? q.lo.y + q.hi.y : q.lo.z + q.hi.z; };
    std::nth_element(ord.begin() + lo, ord.begin() + mid, ord.begin() + hi, [&](int a, int b) { return key(a) < key(b); });
    int a = build(lo, mid), b = build(mid, hi); nd[me].a = a; nd[me].b = b; nd[me].n = 0; return me;
  }
  void done() { ord.resize(p.size()); for (size_t i = 0; i < p.size(); i++) ord[i] = (int)i; nd.clear(); build(0, (int)p.size()); }

  static void test(const Prim& q, int id, const Ray& r, Hit& h) {
    if (q.s == TRI) {
      V3 pv = cross(r.d, q.ay); float det = dot(q.ax, pv); if (std::fabs(det) < 1e-9f) return; float inv = 1 / det; V3 tv = r.o - q.c;
      float u = dot(tv, pv) * inv; if (u < 0 || u > 1) return; V3 qv = cross(tv, q.ax); float v = dot(r.d, qv) * inv; if (v < 0 || u + v > 1) return;
      float t = dot(q.ay, qv) * inv; if (t > 1e-4f && t < h.t) { h.t = t; h.id = id; h.n = q.az; h.l = {u, v, 1 - u - v}; } return;
    }
    V3 o = r.o - q.c; V3 lo{dot(o, q.ax), dot(o, q.ay), dot(o, q.az)}, d{dot(r.d, q.ax), dot(r.d, q.ay), dot(r.d, q.az)};
    auto put = [&](float t, V3 n) { if (t > 1e-4f && t < h.t) { h.t = t; h.id = id; h.l = lo + d * t; h.n = norm(q.ax * n.x + q.ay * n.y + q.az * n.z); } };
    if (q.s == BOX) {
      float t0 = -1e9f, t1 = 1e9f; int a0 = 0, a1 = 0; const float *O = &lo.x, *D = &d.x, *H = &q.h.x;
      for (int i = 0; i < 3; i++) { if (std::fabs(D[i]) < 1e-9f) { if (std::fabs(O[i]) > H[i]) return; continue; } float a = (-H[i] - O[i]) / D[i], b = (H[i] - O[i]) / D[i]; if (a > b) std::swap(a, b); if (a > t0) t0 = a, a0 = i; if (b < t1) t1 = b, a1 = i; }
      if (t0 > t1 || t1 < 1e-4f) return; bool in = t0 < 1e-4f; int a = in ? a1 : a0; V3 n{0, 0, 0}; (&n.x)[a] = (D[a] > 0 ? -1.f : 1.f); put(in ? t1 : t0, n);
    } else if (q.s == ELL) {
      V3 O{lo.x / q.h.x, lo.y / q.h.y, lo.z / q.h.z}, D{d.x / q.h.x, d.y / q.h.y, d.z / q.h.z}; float a = dot(D, D), b = dot(O, D), c = dot(O, O) - 1, k = b * b - a * c; if (k < 0) return; k = std::sqrt(k);
      float t = (-b - k) / a; if (t < 1e-4f) t = (-b + k) / a; V3 P = O + D * t; put(t, {P.x / q.h.x, P.y / q.h.y, P.z / q.h.z});
    } else { // cylinder / cone: radius r at bottom, r*taper at top
      float R = q.h.x, H = q.h.y, k = (q.taper - 1) * R / (2 * H), R0 = R + k * H; // radius(y) = R0 + k*y
      float a = d.x * d.x + d.z * d.z - k * k * d.y * d.y, b = lo.x * d.x + lo.z * d.z - k * d.y * (R0 + k * lo.y), c = lo.x * lo.x + lo.z * lo.z - (R0 + k * lo.y) * (R0 + k * lo.y), D = b * b - a * c;
      if (D >= 0 && std::fabs(a) > 1e-9f) { D = std::sqrt(D); for (float t : {(-b - D) / a, (-b + D) / a}) { float y = lo.y + t * d.y; if (t > 1e-4f && std::fabs(y) <= H) { V3 P = lo + d * t; float rr = R0 + k * y; put(t, {P.x / rr, -k, P.z / rr}); } } }
      if (std::fabs(d.y) > 1e-9f) for (float s : {-1.f, 1.f}) { float t = (s * H - lo.y) / d.y; V3 P = lo + d * t; float rr = R0 + k * s * H; if (P.x * P.x + P.z * P.z <= rr * rr) put(t, {0, s, 0}); }
    }
  }
  Hit trace(const Ray& r, float tmax = 1e9f, bool any = false) const {
    Hit h; h.t = tmax; V3 inv{1 / (std::fabs(r.d.x) < 1e-9f ? 1e-9f : r.d.x), 1 / (std::fabs(r.d.y) < 1e-9f ? 1e-9f : r.d.y), 1 / (std::fabs(r.d.z) < 1e-9f ? 1e-9f : r.d.z)};
    auto hitb = [&](const Node& n) { float a = (n.lo.x - r.o.x) * inv.x, b = (n.hi.x - r.o.x) * inv.x, c = (n.lo.y - r.o.y) * inv.y, d = (n.hi.y - r.o.y) * inv.y, e = (n.lo.z - r.o.z) * inv.z, f = (n.hi.z - r.o.z) * inv.z;
      float t0 = max(max(min(a, b), min(c, d)), min(e, f)), t1 = min(min(max(a, b), max(c, d)), max(e, f)); return t1 >= max(t0, 0.f) && t0 < h.t ? t0 : 1e9f; };
    int st[64], sp = 0; if (hitb(nd[0]) < 1e9f) st[sp++] = 0;
    while (sp) { const Node& n = nd[st[--sp]];
      if (n.n) { for (int i = 0; i < n.n; i++) test(p[ord[n.a + i]], ord[n.a + i], r, h); if (any && h.id >= 0) return h; continue; }
      float a = hitb(nd[n.a]), b = hitb(nd[n.b]); if (a < b) { if (b < 1e9f) st[sp++] = n.b; st[sp++] = n.a; } else { if (a < 1e9f) st[sp++] = n.a; if (b < 1e9f) st[sp++] = n.b; } }
    return h;
  }
};
