"""10-second cartoon test: "Golu aur aakhri laddoo" - temple courtyard, original vanara kid, one gag.
100% code: no downloaded models, no textures.

Run:  python aangan_test.py -- --out frames/ [--res 720x1280] [--samples 24] [--start 1] [--end 240] [--step 1]
or :  blender -b -P aangan_test.py -- ...
      --list 40,60,90   render only these frames      --blend file.blend   also save the scene
Existing frames are skipped, so a stopped render resumes. Pose is computed per frame in animate(t).
"""
import bpy, bmesh, math, os, sys, random, time
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(n, d): return argv[argv.index(n) + 1] if n in argv else d
OUT = arg("--out", "frames"); RES = [int(v) for v in arg("--res", "720x1280").split("x")]
SAMPLES = int(arg("--samples", "24")); FPS = 24
START, END, STEP = int(arg("--start", "1")), int(arg("--end", "240")), int(arg("--step", "1"))
LIST = arg("--list", ""); BLEND = arg("--blend", ""); FUR = float(arg("--fur", "1"))
random.seed(4); rng = np.random.default_rng(4)

bpy.ops.wm.read_factory_settings(use_empty=True)
import addon_utils
try: addon_utils.enable("cycles")
except Exception: pass
sc = bpy.context.scene
COL = bpy.context.collection
sin, cos, pi, rad = math.sin, math.cos, math.pi, math.radians

# ------------------------------------------------------------------ materials
def mat(name, color=(.8, .8, .8), rough=.6, emit=0, metal=0, sss=0, coat=0, sheen=0, attr=False, bump=0, bscale=8, vary=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    def put(k, v):
        if k in p.inputs: p.inputs[k].default_value = v
    put("Base Color", (*color, 1)); put("Roughness", rough); put("Metallic", metal); put("Coat Weight", coat)
    put("Subsurface Weight", sss); put("Subsurface Radius", (.05, .02, .01)); put("Sheen Weight", sheen)
    if emit: put("Emission Color", (*color, 1)); put("Emission Strength", emit)
    if attr:
        a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "Col"; nt.links.new(a.outputs[0], p.inputs["Base Color"])
    if bump or vary:
        tc = nt.nodes.new("ShaderNodeTexCoord"); n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = bscale; n.inputs["Detail"].default_value = 5
        nt.links.new(tc.outputs["Object"], n.inputs["Vector"])
        if bump:
            b = nt.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .03
            nt.links.new(n.outputs[0], b.inputs["Height"]); nt.links.new(b.outputs[0], p.inputs["Normal"])
        if vary:
            r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
            e[0].position, e[1].position = .3, .7
            e[0].color = (*[c * (1 - vary) for c in color], 1); e[1].color = (*[min(1, c * (1 + vary * .6)) for c in color], 1)
            nt.links.new(n.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Base Color"])
    return m

STONE = mat("Stone", (.72, .42, .22), .75, bump=.35, bscale=5, vary=.35)
STONE2 = mat("StoneLight", (.86, .60, .36), .7, bump=.25, bscale=6, vary=.25)
RED = mat("Terracotta", (.50, .12, .06), .7, bump=.2, vary=.25)
GOLD = mat("Gold", (.95, .58, .16), .25, metal=1)
BRASS = mat("Brass", (.85, .52, .17), .3, metal=1)
GREEN = mat("Leaf", (.10, .27, .05), .55, vary=.5, bscale=3)
MARI1 = mat("Marigold", (1, .30, .01), .7); MARI2 = mat("MarigoldY", (1, .62, .03), .7)
FLAME = mat("Flame", (1, .45, .08), emit=22); INNER = mat("Sanctum", (1, .42, .10), emit=1.6)
DARKW = mat("Wood", (.16, .06, .025), .5, bump=.2)
SKIN = mat("Skin", (.86, .50, .33), .5, sss=.12); HEADM = mat("HeadM", rough=.6, attr=True, sss=.08)
LIDM = mat("Lid", (.80, .43, .27), .5, sss=.08)
SAFF = mat("Saffron", (.95, .33, .02), .75, sheen=.4, bump=.1, bscale=40)
SCARF = mat("Scarf", (.62, .03, .04), .75, sheen=.4, bump=.1, bscale=40)
NOSE = mat("Nose", (.22, .07, .05), .3, coat=.5); LIP = mat("Lip", (.27, .06, .045), .5)
MOUTHM = mat("Mouth", rough=.35, attr=True); GLINT = mat("Glint", (1, 1, 1), emit=6)
LADM = mat("Laddoo", (1, .50, .05), .35, coat=.4, sss=.15)
LIMBM = mat("Limb", (.36, .15, .055), .8)
CLOTHF = mat("Flag", (1, .28, .01), .7)

def hair_mat(name, a, b):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p.inputs["Roughness"].default_value = .55
    if "Sheen Weight" in p.inputs: p.inputs["Sheen Weight"].default_value = .3
    hi = nt.nodes.new("ShaderNodeHairInfo"); r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].color = (*b, 1)
    nt.links.new(hi.outputs["Intercept"], r.inputs[0]); nt.links.new(r.outputs[0], p.inputs["Base Color"])
    return m
FURM = hair_mat("Fur", (.24, .085, .03), (.68, .34, .13)); FURL = hair_mat("FurLight", (.62, .36, .18), (.92, .68, .42))

# ------------------------------------------------------------------ geometry helpers
def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); COL.objects.link(o); o.location = loc; o.parent = parent; return o

def mesh(name, v, f, m, parent=None, smooth=True, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(x) for x in v], [], [tuple(x) for x in f]); me.update()
    if smooth: me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    for mm in (m if isinstance(m, (list, tuple)) else [m]): me.materials.append(mm)
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.parent = parent; o.location = loc; return o

def sph(seg=24, rings=12):
    v = [(0, 0, 1)] + [(sin(pi*i/rings)*cos(2*pi*j/seg), sin(pi*i/rings)*sin(2*pi*j/seg), cos(pi*i/rings))
                       for i in range(1, rings) for j in range(seg)] + [(0, 0, -1)]
    f = [(0, 1+j, 1+(j+1) % seg) for j in range(seg)]
    for i in range(rings-2):
        for j in range(seg):
            a, b = 1+i*seg+j, 1+i*seg+(j+1) % seg; f.append((a, a+seg, b+seg, b))
    n = len(v)-1; k = 1+(rings-2)*seg
    f += [(n, k+(j+1) % seg, k+j) for j in range(seg)]
    return np.array(v, float), f

def ball(name, loc, r, m, parent=None, seg=32, rot=None):
    v, f = sph(seg, seg//2); r = (r, r, r) if np.isscalar(r) else r
    o = mesh(name, v*np.array(r), f, m, parent, loc=loc)
    if rot: o.rotation_euler = rot
    return o

def many(name, pts, rs, m, parent=None, seg=8):
    v, f = sph(seg, max(4, seg//2)); V, F = [], []
    for i, (p, r) in enumerate(zip(pts, rs)):
        V.append(v*r+np.array(p)); F += [tuple(k+i*len(v) for k in q) for q in f]
    return mesh(name, np.concatenate(V), F, m, parent)

def lathe(name, prof, m, seg=40, parent=None, loc=(0, 0, 0), wave=None, smooth=True, square=False):
    V, F = [], []
    for i, (r, z) in enumerate(prof):
        for j in range(seg):
            a = 2*pi*j/seg + (pi/seg if square else 0); rr = r*(wave(a, i/(len(prof)-1)) if wave else 1)
            if square: rr = r / max(abs(cos(a)), abs(sin(a)))
            V.append((rr*cos(a), rr*sin(a), z))
    for i in range(len(prof)-1):
        for j in range(seg):
            a, b = i*seg+j, i*seg+(j+1) % seg; F.append((a, b, b+seg, a+seg))
    F.append(tuple(range(seg))[::-1]); F.append(tuple(range((len(prof)-1)*seg, len(prof)*seg)))
    return mesh(name, V, F, m, parent, smooth, loc)

def box(name, c, s, m, bev=.02, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=c); o = bpy.context.object; o.name = name
    o.scale = s; bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(m); o.parent = parent
    if bev:
        b = o.modifiers.new("b", "BEVEL"); b.width = bev; b.segments = 2
    return o

def tube_pts(P, R, sides=14):
    """P: (n,3) centre line -> ring verts, plus frames"""
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]+1e-9
    ref = np.array([0, 1, 0.01]) if abs(T[0][1]) < .8 else np.array([1, 0, 0.01])
    N = []
    for t in T:
        ref = ref-t*np.dot(ref, t); ref /= np.linalg.norm(ref)+1e-9; N.append(ref.copy())
    N = np.array(N); B = np.cross(T, N); a = np.linspace(0, 2*pi, sides, endpoint=False)
    ring = P[:, None] + np.asarray(R)[:, None, None]*(np.cos(a)[None, :, None]*N[:, None]+np.sin(a)[None, :, None]*B[:, None])
    return ring.reshape(-1, 3), T, N, B

def tube_faces(n, sides=14):
    f = [(i*sides+j, i*sides+(j+1) % sides, (i+1)*sides+(j+1) % sides, (i+1)*sides+j) for i in range(n-1) for j in range(sides)]
    return f+[tuple(range(sides))[::-1], tuple(range((n-1)*sides, n*sides))]

def set_co(o, v):
    o.data.vertices.foreach_set("co", np.asarray(v, np.float32).ravel()); o.data.update()

def hair_obj(name, roots, dirs, length, rad_, m, parent=None, nseg=4, droop=0.0):
    n = len(roots); h = bpy.data.hair_curves.new(name); h.add_curves([nseg]*n)
    o = bpy.data.objects.new(name, h); COL.objects.link(o); o.parent = parent; h.materials.append(m)
    set_hair(o, roots, dirs, length, nseg, droop)
    r = h.attributes.get("radius") or h.attributes.new("radius", "FLOAT", "POINT")
    r.data.foreach_set("value", np.tile(np.linspace(1, .15, nseg)*rad_, n).astype(np.float32))
    return o
def set_hair(o, roots, dirs, length, nseg=4, droop=0.0):
    s = np.linspace(0, 1, nseg)[None, :, None]; L = np.asarray(length).reshape(-1, 1, 1)
    P = roots[:, None]+dirs[:, None]*s*L+np.array([0, 0, -1.])*droop*s**2*L
    o.data.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); o.data.update_tag()

def surface_samples(o, n, keep):
    me = o.data; me.calc_loop_triangles(); co = np.array([v.co for v in me.vertices]); no = np.array([v.normal for v in me.vertices])
    tri = np.array([t.vertices for t in me.loop_triangles]); A, B, C = co[tri[:, 0]], co[tri[:, 1]], co[tri[:, 2]]
    ar = np.linalg.norm(np.cross(B-A, C-A), axis=1); idx = rng.choice(len(tri), n, p=ar/ar.sum())
    u, v = rng.random(n), rng.random(n); fl = u+v > 1; u[fl], v[fl] = 1-u[fl], 1-v[fl]; w = 1-u-v
    P = A[idx]*w[:, None]+B[idx]*u[:, None]+C[idx]*v[:, None]
    N = no[tri[idx, 0]]*w[:, None]+no[tri[idx, 1]]*u[:, None]+no[tri[idx, 2]]*v[:, None]
    N /= np.linalg.norm(N, axis=1)[:, None]; k = keep(P); return P[k], N[k]

def comb(N, flow, amt, jit=.18):
    d = N+np.asarray(flow)*amt+rng.normal(0, jit, N.shape); return d/np.linalg.norm(d, axis=1)[:, None]

# ------------------------------------------------------------------ SET: temple courtyard
def floor():
    o = mesh("Floor", [(-14, -9, 0), (14, -9, 0), (14, 12, 0), (-14, 12, 0)], [(0, 1, 2, 3)], mat("FloorM", (.6, .38, .22), .42, bump=.12, bscale=3))
    nt = o.data.materials[0].node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord"); b = nt.nodes.new("ShaderNodeTexBrick")
    b.inputs["Color1"].default_value = (.60, .37, .20, 1); b.inputs["Color2"].default_value = (.74, .50, .30, 1)
    b.inputs["Mortar"].default_value = (.22, .11, .06, 1); b.inputs["Scale"].default_value = 1
    b.inputs["Mortar Size"].default_value = .012; b.inputs["Brick Width"].default_value = .8; b.inputs["Row Height"].default_value = .8
    nt.links.new(tc.outputs["Object"], b.inputs["Vector"]); nt.links.new(b.outputs[0], p.inputs["Base Color"])
floor()

def rangoli(cx, cy, R):
    cols = [mat("Rg%d" % i, c, .9) for i, c in enumerate([(.9, .05, .12), (1, .75, .05), (.95, .95, .9), (.05, .35, .6), (.9, .2, .5), (.1, .5, .15)])]
    def petals(n, r0, r1, w, m, z, off=0):
        V, F = [], []
        for k in range(n):
            a = 2*pi*(k+off)/n; base = len(V)
            for s in np.linspace(0, 2*pi, 20, endpoint=False):
                rr = (r0+r1)/2+(r1-r0)/2*cos(s); ww = w*sin(s)*(1-.35*cos(s))
                V.append((cx+rr*cos(a)-ww*sin(a), cy+rr*sin(a)+ww*cos(a), z))
            F.append(tuple(range(base, base+20)))
        mesh("Petal", V, F, m, smooth=False)
    def disc(r, m, z): mesh("Disc", [(cx+r*cos(a), cy+r*sin(a), z) for a in np.linspace(0, 2*pi, 64, endpoint=False)], [tuple(range(64))], m, smooth=False)
    disc(R, cols[2], .002); disc(R*.96, cols[0], .003); petals(24, R*.74, R*.95, R*.072, cols[1], .004)
    disc(R*.72, cols[2], .005); disc(R*.69, cols[3], .006); petals(12, R*.36, R*.68, R*.092, cols[4], .007); petals(12, R*.42, R*.62, R*.05, cols[2], .008)
    disc(R*.34, cols[1], .009); petals(8, R*.08, R*.32, R*.050, cols[0], .010); disc(R*.07, cols[2], .011)
rangoli(.05, -.05, 1.15)

def temple():
    y = 3.4
    for i in range(3): box("Step", (0, y-1.0+i*.28, .08+i*.16), (3.4-i*.1, .9, .16), STONE2)
    box("Plinth", (0, y+1.8, .24), (8.5, 3.4, .48), STONE); box("PlinthRim", (0, y+1.8, .47), (8.6, 3.5, .07), STONE2)
    prof = [(.23, 0), (.23, .12), (.19, .14), (.19, .22), (.21, .25), (.15, .30), (.13, .55), (.17, .62), (.13, .69), (.12, 1.2),
            (.16, 1.26), (.18, 1.33), (.14, 1.40), (.12, 1.46), (.15, 1.66), (.22, 1.74), (.25, 1.80), (.25, 1.90)]
    for x in (-2.75, -.95, .95, 2.75):
        lathe("Pillar", prof, STONE2, 32, loc=(x, y+.35, .5), wave=lambda a, t: 1+(.035*cos(a*12) if .3 < t < .75 else 0))
        for z, r in ((1.12, .175), (1.83, .19)): lathe("Ring", [(r-.02, -.02), (r+.01, 0), (r-.02, .02)], GOLD, 32, loc=(x, y+.35, z))
    box("Lintel", (0, y+.4, 2.52), (7.4, .62, .26), STONE); box("Cornice", (0, y+.35, 2.72), (7.8, .85, .12), STONE2); box("Cornice2", (0, y+.4, 2.86), (7.3, .7, .14), RED)
    many("Dentil", [(x, y-.09, 2.62) for x in np.arange(-3.7, 3.71, .2)], [.05]*38, GOLD, seg=10)
    # cusped arches between the pillars
    for cx, w in ((-1.85, .72), (0, .76), (1.85, .72)):
        outer = [(-w-.06, .62), (w+.06, .62)]; pts = []
        for s in np.linspace(0, pi, 61): pts.append((cx-w*cos(s), 1.92+.42*sin(s)**.8-.05*abs(sin(s*5)), ))
        V = [(px, y+.2, pz) for px, pz in pts]+[(px, y+.2, 2.42) for px, _ in pts]; n = len(pts)
        V += [(a, b+.28, c) for a, b, c in V]
        F = [(i, i+1, n+i+1, n+i) for i in range(n-1)]+[(2*n+i, 3*n+i, 3*n+i+1, 2*n+i+1) for i in range(n-1)]+[(i, 2*n+i, 2*n+i+1, i+1) for i in range(n-1)]
        mesh("Arch", V, F, STONE2, smooth=False)
    # back wall, door, glowing sanctum
    for x in (-2.35, 2.35): box("Wall", (x, y+1.9, 1.5), (3.3, .3, 2.1), RED)
    box("WallTop", (0, y+1.9, 2.4), (1.5, .3, .5), RED)
    for x in (-.72, .72): box("Jamb", (x, y+1.72, 1.35), (.16, .2, 1.75), GOLD, .03)
    box("JambTop", (0, y+1.72, 2.2), (1.7, .22, .16), GOLD, .03)
    mesh("Glow", [(-.7, y+2.6, .5), (.7, y+2.6, .5), (.7, y+2.6, 2.3), (-.7, y+2.6, 2.3)], [(0, 1, 2, 3)], INNER)
    nt = INNER.node_tree; pb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"); tc = nt.nodes.new("ShaderNodeTexCoord"); dv = nt.nodes.new("ShaderNodeVectorMath"); dv.operation = "DISTANCE"
    dv.inputs[1].default_value = (0, y+2.6, 1.25); rr = nt.nodes.new("ShaderNodeValToRGB"); e = rr.color_ramp.elements; e[0].color = (1, .50, .12, 1); e[1].color = (.10, .015, .005, 1); e[1].position = .95; e.new(.35).color = (.75, .20, .03, 1)
    nt.links.new(tc.outputs["Object"], dv.inputs[0]); nt.links.new(dv.outputs["Value"], rr.inputs[0]); nt.links.new(rr.outputs[0], pb.inputs["Emission Color"]); pb.inputs["Base Color"].default_value = (.02, .01, .01, 1)
    lathe("Samai", [(.2, 0), (.2, .03), (.06, .08), (.035, .14), (.05, .2), (.03, .26), (.03, .55), (.055, .6), (.03, .65), (.03, .72), (.17, .78), (.18, .81), (.03, .80), (.03, .92), (.05, .96), (.005, 1.05)], BRASS, 32, loc=(0, y+2.0, .48))
    for a in np.linspace(0, 2*pi, 7, endpoint=False): FL.append(lathe("Flame", [(.002, 0), (.017, .015), (.021, .035), (.012, .07), (.001, .105)], FLAME, 12, loc=(.155*cos(a), y+2.0+.155*sin(a), 1.29)))
    for x in (-2.0, 2.0):   # niches with a lamp
        box("Niche", (x, y+1.73, 1.45), (.62, .06, .95), STONE2); box("NicheD", (x, y+1.70, 1.42), (.44, .05, .75), DARKW)
        diya(x, y+1.58, 1.06, 1.4, light=3)
    # shikhara (tower)
    def tower(cx, cy, z0, w, h):
        n = 15
        for i in range(n):
            t = i/n; ww = w*(1-t**1.7*.80); hh = h/n
            lathe("Tier", [(ww, 0), (ww*1.04, hh*.25), (ww*1.04, hh*.55), (ww*.95, hh*.7), (ww*.95, hh)], STONE if i % 2 else STONE2, 4*8, loc=(cx, cy, z0+i*hh), square=True, smooth=False)
        for a in range(4):
            c, s = round(cos(a*pi/2)), round(sin(a*pi/2))
            for i in range(n):
                t = i/n; ww = w*(1-t**1.7*.80)
                box("Rib", (cx+c*ww, cy+s*ww, z0+(i+.5)*h/n), (ww*.5, ww*.5, h/n*.8), RED if i % 3 == 0 else STONE2, .02)
        lathe("Amalaka", [(.1*w, 0), (.33*w, .06*w), (.38*w, .15*w), (.33*w, .24*w), (.1*w, .3*w)], STONE2, 48, loc=(cx, cy, z0+h), wave=lambda a, t: 1+.06*cos(a*16))
        lathe("Kalash", [(.05*w, 0), (.17*w, .06*w), (.20*w, .16*w), (.10*w, .27*w), (.07*w, .3*w), (.10*w, .34*w), (.04*w, .42*w), (.008*w, .62*w)], GOLD, 32, loc=(cx, cy, z0+h+.28*w))
    tower(0, y+2.6, 2.9, 1.25, 3.0); tower(-2.5, y+2.4, 2.9, .72, 1.5); tower(2.5, y+2.4, 2.9, .72, 1.5)

def diya(x, y, z, s=1, light=0):
    lathe("Diya", [(.03*s, 0), (.055*s, .01*s), (.075*s, .035*s), (.07*s, .04*s), (.05*s, .02*s)], RED, 20, loc=(x, y, z))
    f = lathe("Flame", [(.002*s, 0), (.013*s, .012*s), (.016*s, .025*s), (.009*s, .05*s), (.001*s, .075*s)], FLAME, 12, loc=(x, y, z+.035*s)); FL.append(f)
    if light:
        l = bpy.data.lights.new("DiyaL", "POINT"); l.energy = light; l.color = (1, .5, .15); l.shadow_soft_size = .05
        o = bpy.data.objects.new("DiyaL", l); COL.objects.link(o); o.location = (x, y-.05, z+.16*s)
FL = []
temple()
for i, a in enumerate(np.linspace(0, 2*pi, 12, endpoint=False)):
    if i != 9: diya(.05+1.32*cos(a), -.05+1.32*sin(a), 0, 1.0, light=1.1 if i in (1, 3, 5, 7, 11) else 0)
for x in (-1.45, -1.1, 1.1, 1.45): diya(x, 2.2, .16, 1.2)

def garland(a, b, sag, r=.045, m=None):
    a, b = np.array(a), np.array(b); n = int(np.linalg.norm(b-a)*1.25/(r*1.5)); t = np.linspace(0, 1, n)
    P = a+(b-a)*t[:, None]; P[:, 2] -= sag*4*t*(1-t)
    for k, mm in enumerate((MARI1, MARI2)):
        idx = [i for i in range(n) if (i//4) % 2 == k]
        pts = [P[i]+rng.normal(0, r*.35, 3)*1.0 for i in idx for _ in range(4)]
        if pts: many("Garland", pts, [r*.72]*len(pts), mm, seg=8)
for x0, x1 in ((-3.6, -1.9), (-1.9, -.65), (-.65, .65), (.65, 1.9), (1.9, 3.6)): garland((x0, 3.4, 2.46), (x1, 3.4, 2.46), .22)
for x in (-1.9, -.65, .65, 1.9): garland((x, 3.38, 2.46), (x+.001, 3.38, 1.85), 0, .05)

# courtyard side walls + tulsi + trees
for sx in (-1, 1):
    box("SideWall", (sx*4.6, 1.6, .75), (.4, 7.5, 1.5), STONE); box("SideCap", (sx*4.6, 1.6, 1.55), (.6, 7.6, .14), STONE2)
def leaves(name, c, R, n, size, m=GREEN):
    d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P = np.array(c)+d*np.array(R)*(rng.random((n, 1))**.35)
    u = np.cross(d+rng.normal(0, .5, d.shape), [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None]+1e-9
    w = np.cross(d+rng.normal(0, .6, d.shape), u); w /= np.linalg.norm(w, axis=1)[:, None]+1e-9
    s = size*rng.uniform(.6, 1.3, (n, 1)); V = np.stack([P-w*s, P+u*s*.45, P+w*s, P-u*s*.45], 1).reshape(-1, 3)
    return mesh(name, V, [(4*i, 4*i+1, 4*i+2, 4*i+3) for i in range(n)], m)
box("TulsiB", (-2.15, 1.35, .10), (.80, .80, .20), RED); box("TulsiM", (-2.15, 1.35, .42), (.56, .56, .5), STONE2); box("TulsiT", (-2.15, 1.35, .70), (.70, .70, .10), RED)
mesh("Om", [(-2.15+.13*cos(a), 1.065, .43+.13*sin(a)) for a in np.linspace(0, 2*pi, 32, endpoint=False)], [tuple(range(32))[::-1]], RED)
leaves("Tulsi", (-2.15, 1.35, 1.12), (.33, .33, .42), 1500, .055); diya(-2.15, 1.02, .75, 1.3, light=1.5)
for x, y, z, r in ((-5.6, 7, 3.6, 2.2), (5.7, 6.4, 3.4, 2.1), (-7, 3, 3.2, 2), (7.2, 3.5, 3.6, 2.2), (-3.9, 9.5, 3.5, 1.8), (4.2, 10, 3.8, 1.9)):
    leaves("Tree", (x, y, z), (r, r, r*.8), 9000, .16); lathe("Trunk", [(.28, 0), (.18, 1), (.2, 3)], DARKW, 12, loc=(x, y, 0))
# flower pots on the right
for x, y in ((2.05, 1.5), (2.55, 1.15)):
    lathe("Pot", [(.13, 0), (.2, .18), (.22, .3), (.25, .31), (.25, .36), (.2, .36)], RED, 28, loc=(x, y, 0)); leaves("PotL", (x, y, .6), (.3, .3, .28), 700, .07)
    P = rng.normal(size=(26, 3)); P /= np.linalg.norm(P, axis=1)[:, None]; many("PotF", P*[.3, .3, .27]+[x, y, .63], [.045]*26, MARI2 if x < 2.3 else MARI1)

# temple bell (swings when Golu lands)
bellE = empty("BellPivot", (0, 3.1, 2.5)); box("BellBar", (0, 0, -.12), (.022, .022, .28), BRASS, 0, bellE)
lathe("Bell", [(.02, 0), (.07, -.02), (.10, -.07), (.115, -.17), (.14, -.25), (.18, -.30), (.185, -.32), (.16, -.32)], BRASS, 40, bellE, (0, 0, -.24))
ball("Clapper", (0, 0, -.57), .035, BRASS, bellE, 16)

# flag on the tower
flagN = (14, 7); flag = mesh("FlagO", [(0, 0, 0)]*(14*7), [(i*7+j, i*7+j+1, (i+1)*7+j+1, (i+1)*7+j) for i in range(13) for j in range(6)], CLOTHF)
box("FlagPole", (0.0, 6.0, 7.05), (.035, .035, 1.0), GOLD, 0)

# pedestal + brass plate + the last laddoo
PX = .62; pedE = empty("Ped", (PX, 0, 0))
lathe("Pedestal", [(.25, 0), (.25, .05), (.21, .07), (.17, .12), (.13, .22), (.13, .30), (.17, .38), (.23, .42), (.25, .44), (.25, .49), (.22, .5)], STONE2, 40, pedE, wave=lambda a, t: 1+.025*cos(a*12))
lathe("PedRing", [(.255, -.018), (.27, 0), (.255, .018)], GOLD, 40, pedE, (0, 0, .465))
plateE = empty("Plate", (0, 0, .5), pedE); lathe("Thali", [(.02, .004), (.17, .004), (.21, .035), (.222, .035), (.18, -.004), (.02, -.004)], BRASS, 48, plateE, (0, 0, .008))
LR = .105; k = np.arange(170)+.5; ph = np.arccos(1-2*k/170); th = pi*(1+5**.5)*k
Pb = np.stack([np.cos(th)*np.sin(ph), np.sin(th)*np.sin(ph), np.cos(ph)], 1)*LR*.86
laddoo = empty("LaddooE"); many("Boondi", Pb+rng.normal(0, .003, Pb.shape), rng.uniform(.015, .021, 170), LADM, laddoo, 10); ball("Core", (0, 0, 0), LR*.88, LADM, laddoo, 24)

# ------------------------------------------------------------------ CHARACTER: Golu
root = empty("Golu"); neck = empty("Neck", (0, 0, .70), root)
HC = np.array([0, -.02, .29])      # head centre in neck space

def smooth_union(name, parts, vox, it, parent):
    V, F = [], []; sv, sf = sph(40, 20)
    for c, r in parts:
        b = sum(len(x) for x in V); V.append(sv*np.array(r)+np.array(c)); F += [tuple(i+b for i in q) for q in sf]
    o = mesh(name, np.concatenate(V), F, HEADM, None)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    m = o.modifiers.new("r", "REMESH"); m.mode = "VOXEL"; m.voxel_size = vox
    s = o.modifiers.new("s", "SMOOTH"); s.iterations = it; s.factor = .5
    for n in ("r", "s"): bpy.ops.object.modifier_apply(modifier=n)
    o.select_set(False); o.data.polygons.foreach_set("use_smooth", [True]*len(o.data.polygons)); o.parent = parent; return o

EX, EZ = .128, .065
head = smooth_union("Head", [((0, 0, .02), (.35, .31, .32)), ((0, -.02, -.10), (.33, .28, .22)), ((0, -.21, -.125), (.205, .155, .135)),
                             ((-.19, -.13, -.10), (.13, .13, .12)), ((.19, -.13, -.10), (.13, .13, .12))], .014, 9, neck)
head.location = HC
def face_mask(P):     # 1 = bare skin
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    e = np.minimum(np.hypot((np.abs(x)-EX)/.155, (z-EZ-.012)/.165), np.hypot(x/.285, (z+.12)/.165)); return (y < -.06) & (e < 1), e
def color_mesh(o, fn):
    P = np.array([v.co for v in o.data.vertices]); c = np.ones((len(P), 4), np.float32); c[:, :3] = fn(P)
    a = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", c.ravel())
def head_col(P):
    k, e = face_mask(P); s = np.where(P[:, 1] < -.06, np.clip((1.04-e)/.08, 0, 1), 0)[:, None]
    skin = np.array([.88, .53, .35])*np.ones_like(P); bl = np.exp(-(((np.abs(P[:, 0])-.215)/.06)**2+((P[:, 2]+.075)/.05)**2))[:, None]
    skin = skin*(1-.6*bl)+np.array([.92, .25, .18])*.6*bl; return skin*s+np.array([.36, .15, .055])*(1-s)
color_mesh(head, head_col)
hb = head.shape_key_add(name="Basis"); hv = np.array([v.co for v in head.data.vertices])
for sx, nme in ((-1, "puffL"), (1, "puffR")):
    kb = head.shape_key_add(name=nme); d = hv-np.array([sx*.20, -.16, -.12]); g = np.exp(-(np.sum(d*d, 1)/.105**2))[:, None]
    nn = np.array([sx*.72, -.62, -.08]); kb.data.foreach_set("co", (hv+nn*g*.125).astype(np.float32).ravel()); kb.value = 0
kb = head.shape_key_add(name="jaw"); g = np.clip((-.245-hv[:, 2])/.05, 0, 1)*np.clip((-hv[:, 1])/.2, 0, 1)
kb.data.foreach_set("co", (hv+np.stack([0*g, .004*g, -.035*g], 1)).astype(np.float32).ravel()); kb.value = 0
bvh = BVHTree.FromPolygons([tuple(v) for v in hv], [tuple(p.vertices) for p in head.data.polygons])
def proj(x, z, off):
    h = bvh.ray_cast(Vector((x, -2, z)), Vector((0, 1, 0)))
    return np.array(h[0])+np.array(h[1])*off if h[0] else np.array([x, -.3, z])

# fur
f2, _ = 0, 0
P, N = surface_samples(head, int(30000*FUR), lambda P: ~face_mask(P)[0])
fl = np.stack([np.sign(P[:, 0])*.35, .55+0*P[:, 0], np.where(P[:, 2] > .1, .15, -.7)], 1)
top = np.exp(-((P[:, 0]/.09)**2+((P[:, 1]+.06)/.14)**2))*(P[:, 2] > .2)
L = rng.uniform(.026, .044, len(P))+top*rng.uniform(.03, .12, len(P)); fl[top > .25] = (0, -.25, 1.2)
hair_obj("FurHead", P, comb(N, fl, .8), L, .0022, FURM, head)

# ears
ears = []
for sx in (-1, 1):
    e = empty("Ear", tuple(HC+np.array([sx*.335, .02, .03])), neck); ears.append(e)
    a = ball("EarO", (sx*.085, 0, .01), (.115, .045, .125), LIMBM, e); ball("EarI", (sx*.09, -.026, .005), (.082, .03, .092), SKIN, e)
    P, N = surface_samples(a, int(3600*FUR), lambda P: ~((P[:, 1] < -.0) & (np.hypot(P[:, 0]/.092, P[:, 2]/.10) < 1)))
    hair_obj("FurEar", P, comb(N, (sx*.4, .2, .3), .5), rng.uniform(.02, .036, len(P)), .002, FURM, a)

# eyes: ball + lids + glint
def eye_mat():
    m = mat("Eye", (1, 1, 1), .08, coat=1); nt = m.node_tree; p = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY"; mp.inputs[1].default_value = (1, 0, 1)
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = "LENGTH"; r = nt.nodes.new("ShaderNodeValToRGB"); cr = r.color_ramp
    ml = nt.nodes.new("ShaderNodeMath"); ml.operation = "DIVIDE"; ml.inputs[1].default_value = .112
    st = [(0, (.006, .004, .004)), (.30, (.006, .004, .004)), (.33, (.42, .17, .03)), (.50, (.22, .07, .015)), (.57, (.04, .012, .006)), (.605, (.90, .89, .86))]
    cr.elements[0].position, cr.elements[0].color = st[0][0], (*st[0][1], 1); cr.elements[1].position, cr.elements[1].color = st[-1][0], (*st[-1][1], 1)
    for q, c in st[1:-1]: cr.elements.new(q).color = (*c, 1)
    L_ = nt.links.new; L_(tc.outputs["Object"], mp.inputs[0]); L_(mp.outputs[0], ln.inputs[0]); L_(ln.outputs["Value"], ml.inputs[0]); L_(ml.outputs[0], r.inputs[0]); L_(r.outputs[0], p.inputs["Base Color"])
    return m
EYEM = eye_mat(); eyes = []
def shell(name, r, m, parent):     # back half sphere, turned forward = lid closes
    v, f = sph(40, 20); v = v[:, [0, 2, 1]]; keep = v[:, 1] > -.02; ix = {i: n for n, i in enumerate(np.where(keep)[0])}
    o = mesh(name, v[keep]*r, [tuple(ix[i] for i in q) for q in f if all(keep[i] for i in q)], m, parent)
    s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = .007; s.offset = 1; return o
for sx in (-1, 1):
    e = empty("EyeE", tuple(HC+np.array([sx*EX, -.212, EZ])), neck); b = ball("EyeBall", (0, 0, 0), .112, EYEM, e, 48)
    up = shell("LidU", .115, LIDM, e); lo = shell("LidL", .1145, LIDM, e)
    q = np.linspace(rad(8), rad(172), 26); v, *_ = tube_pts(np.stack([np.cos(q)*.1215, 0*q-.002, np.sin(q)*.1215], 1), .0058*np.sin(q)**.4, 8); mesh("Lash", v, tube_faces(26, 8), NOSE, up)
    g = ball("Gl", (-.040, -.098, .045), .017, GLINT, e, 12); g2 = ball("Gl2", (.038, -.104, -.035), .008, GLINT, e, 10)
    br = empty("Brow", tuple(HC+np.array([sx*EX, -.292, EZ+.165])), neck); q = np.linspace(-1, 1, 9)
    v, *_ = tube_pts(np.stack([q*.082, .035*q**2, -.022*q**2], 1), .017*(1-.55*np.abs(q)**2.5)); mesh("BrowM", v, tube_faces(9), NOSE, br)
    eyes.append((e, b, up, lo, br, sx, (g, g2)))
ball("NoseO", tuple(HC+np.array([0, -.362, -.055])), (.044, .026, .028), NOSE, neck)

# mouth: patch + lips projected on the face, one shape key per expression
MZ = -.142; NU, NV = 33, 21
EXPR = {  # w, corner L, corner R, up, low
    "neutral": (.085, .008, .008, 0, .002), "smile": (.135, .052, .052, 0, .003), "grin": (.150, .056, .056, .004, .082), "oh": (.050, 0, 0, .034, .058),
    "big": (.112, .008, .008, .056, .100), "sad": (.075, -.024, -.024, .003, 0), "smirk": (.115, .006, .058, 0, .002), "chew": (.060, -.004, -.004, .006, .010)}
def mouth_shape(p):
    w, cl, cr_, up, lo = p; u = np.linspace(-1, 1, NU); c = np.where(u < 0, cl, cr_)*u**2; b = np.clip(1-u**2, 0, 1)
    zu, zl = c+up*b**.6, c-lo*b**.6; pv = []
    for i in range(NU):
        for j in range(NV): pv.append(proj(u[i]*w, MZ+zl[i]+(zu[i]-zl[i])*j/(NV-1), .0035))
    ro = np.concatenate([np.array([proj(u[i]*w, MZ+zu[i], .004) for i in range(NU)]), np.array([proj(u[i]*w, MZ+zl[i], .004) for i in range(NU-1, -1, -1)])])
    ro[NU] += (.0005, 0, -.001); ro[-1] += (-.0005, 0, -.001)
    tv = np.concatenate([tube_pts(ro[:NU], np.full(NU, .0062), 8)[0], tube_pts(ro[NU:], np.full(NU, .0062), 8)[0]]); return np.array(pv), tv
pv, tv = mouth_shape(EXPR["neutral"])
mp = mesh("MouthP", pv, [(i*NV+j, (i+1)*NV+j, (i+1)*NV+j+1, i*NV+j+1) for i in range(NU-1) for j in range(NV-1)], MOUTHM, neck); mp.location = HC
tf = tube_faces(NU, 8); lips = mesh("Lips", tv, tf+[tuple(i+NU*8 for i in q) for q in tf], LIP, neck); lips.location = HC
c = np.ones((NU*NV, 4), np.float32)
for i in range(NU):
    for j in range(NV):
        u, v = -1+2*i/(NU-1), j/(NV-1); col = (.11, .012, .012)
        if v > .74 and abs(u) < .86: col = (.93, .90, .84)
        elif (u/.62)**2+((v-.05)/.42)**2 < 1: col = (.80, .20, .20)
        c[i*NV+j, :3] = col
mp.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", c.ravel())
for o in (mp, lips): o.shape_key_add(name="Basis")
for n, p in EXPR.items():
    if n == "neutral": continue
    a, b = mouth_shape(p)
    for o, vv in ((mp, a), (lips, b)): kb = o.shape_key_add(name=n); kb.data.foreach_set("co", vv.astype(np.float32).ravel()); kb.value = 0

# body + fur + clothes
body = smooth_union("Body", [((0, 0, .36), (.245, .215, .235)), ((0, 0, .56), (.175, .155, .20))], .016, 8, root)
bel = lambda P: (P[:, 1] < -.02) & (np.hypot(P[:, 0]/.165, (P[:, 2]-.44)/.22) < 1)
color_mesh(body, lambda P: np.where(bel(P)[:, None], np.array([.80, .52, .30]), np.array([.36, .15, .055])))
for m, kf, n in ((FURM, lambda P: ~bel(P) & (P[:, 2] > .30), 15000), (FURL, lambda P: bel(P) & (P[:, 2] > .30), 15000)):
    P, N = surface_samples(body, int(n*FUR), kf); hair_obj("FurBody", P, comb(N, (0, 0, -1), .9), rng.uniform(.028, .045, len(P)), .0022, m, body)
pl = lambda a, t: 1+.022*sin(a*22)*(1-t*.5)
lathe("Dhoti", [(.10, .13), (.19, .15), (.245, .21), (.268, .29), (.268, .36), (.255, .405), (.24, .405)], SAFF, 132, root, wave=pl)
lathe("Waist", [(.250, -.018), (.272, -.008), (.272, .010), (.250, .02)], GOLD, 48, root, (0, 0, .392))
q = np.linspace(0, 1, 12); v, *_ = tube_pts(np.stack([.0+.03*np.sin(q*4), -.262-.028*np.sin(q*pi), .38-q*.22], 1), .038*(1-.25*q), 14); mesh("Patka", v, tube_faces(12), SCARF, root)
v = []; nS = 40
for i in range(nS):
    a = 2*pi*i/nS
    for j in range(12): bb = 2*pi*j/12; rr = .165+.045*cos(bb)*(1+.12*sin(a*9)); v.append((rr*cos(a), rr*.92*sin(a)-.005, .665+.038*sin(bb)-.035*max(0, -sin(a))+.01*sin(a*5)))
mesh("ScarfR", v, [(i*12+j, ((i+1) % nS)*12+j, ((i+1) % nS)*12+(j+1) % 12, i*12+(j+1) % 12) for i in range(nS) for j in range(12)], SCARF, root)
ball("Knot", (.07, -.185, .625), (.042, .035, .038), SCARF, root); tailE = empty("ScarfTail", (.075, -.195, .615), root)
for r_, l_ in ((-.25, .17), (.3, .14)):
    q = np.linspace(0, 1, 8); v, *_ = tube_pts(np.stack([q*l_*sin(r_), -.015*np.sin(q*3), -q*l_], 1), .012+.026*q, 12); v[:, 1] *= .5; mesh("ST", v, tube_faces(8, 12), SCARF, tailE)

# rubber-hose limbs and tail (rebuilt every frame)
NL = 16
class Limb:
    def __init__(s, name, r, n=NL, hairs=4500, m=LIMBM, hl=(.022, .036)):
        s.r = np.asarray(r); s.n = n; s.o = mesh(name, np.zeros((n*14, 3)), tube_faces(n), m); h = int(hairs*FUR)
        s.t, s.a, s.L = rng.random(h)*.97, rng.random(h)*2*pi, rng.uniform(*hl, h); s.j = rng.normal(0, .16, (h, 3))
        s.h = hair_obj(name+"F", np.zeros((h, 3)), np.ones((h, 3)), s.L, .0021, FURM) if h else None
    def set(s, P, k=1.0):
        R = s.r*k; v, T, N, B = tube_pts(P, R); set_co(s.o, v)
        if s.h is None: return
        x = s.t*(s.n-1); i = np.minimum(x.astype(int), s.n-2); f = (x-i)[:, None]; g = lambda A: A[i]*(1-f)+A[i+1]*f
        nn = np.cos(s.a)[:, None]*g(N)+np.sin(s.a)[:, None]*g(B); d = nn*.75+g(T)*.8+s.j; d /= np.linalg.norm(d, axis=1)[:, None]
        set_hair(s.h, g(np.asarray(P))+nn*(g(R[:, None])*.97), d, s.L)
def hose(a, b, L, pole):
    a, b, pole = np.array(a), np.array(b), np.array(pole); d = np.linalg.norm(b-a); bend = math.sqrt(max(0, L*L-d*d))*.62
    c = (a+b)/2+pole/np.linalg.norm(pole)*bend; t = np.linspace(0, 1, NL)[:, None]; return (1-t)**2*a+2*t*(1-t)*c+t*t*b
armR = np.interp(np.linspace(0, 1, NL), [0, .5, 1], [.060, .050, .044]); legR = np.interp(np.linspace(0, 1, NL), [0, .5, 1], [.085, .066, .052])
arms = [Limb("ArmL", armR), Limb("ArmR", armR)]; legs = [Limb("LegL", legR, hairs=3500), Limb("LegR", legR, hairs=3500)]
tail = Limb("Tail", np.interp(np.linspace(0, 1, 26), [0, .7, .85, .95, 1], [.034, .030, .042, .036, .01]), 26, 6500, hl=(.024, .05))
puffs = [ball("DhotiLeg", (0, 0, 0), (.125, .125, .12), SAFF) for _ in "LR"]
hands, feet = [], []
for sx in (-1, 1):
    h = empty("Hand"); hands.append(h); ball("Palm", (0, 0, -.035), (.056, .040, .060), SKIN, h, 24)
    for i, (x, l, r) in enumerate(((-.036, .040, -.25), (0, .048, 0), (.036, .040, .25))): ball("Fing", (x*1.15, -.004, -.095), (.0205, .021, l), SKIN, h, 16, (0, -r, 0))
    ball("Thumb", (-sx*.055, -.022, -.045), (.020, .020, .038), SKIN, h, 16, (0, sx*.75, 0))
    lathe("Kada", [(.045, -.012), (.056, 0), (.045, .012)], GOLD, 28, h, (0, 0, .025))
    f = empty("Foot"); feet.append(f); ball("FootM", (0, -.045, .0), (.075, .125, .052), SKIN, f, 28)
    for i in range(4): ball("Toe", ((i-1.5)*.037, -.155+.012*abs(i-1.5), -.008), (.023, .030, .026), SKIN, f, 14)

# ------------------------------------------------------------------ animation curves
def ease(k, x):
    if k == "lin": return x
    if k == "in": return x*x
    if k == "out": return 1-(1-x)**2
    if k == "back": s = 2.2; x -= 1; return x*x*((s+1)*x+s)+1
    if k == "hold": return 0 if x < 1 else 1
    return x*x*(3-2*x)
def K(t, keys):
    if t <= keys[0][0]: return keys[0][1]
    for a, b in zip(keys, keys[1:]):
        if t < b[0]:
            x = ease(b[2] if len(b) > 2 else "io", (t-a[0])/(b[0]-a[0])); p, q = a[1], b[1]
            return tuple(m+(n-m)*x for m, n in zip(p, q)) if isinstance(p, tuple) else p+(q-p)*x
    return keys[-1][1]
def bump(t, c, w): return max(0, 1-((t-c)/w)**2) if abs(t-c) < w else 0
def ring(t, t0, a, fr, dec): return a*math.exp(-(t-t0)*dec)*sin((t-t0)*fr*2*pi) if t > t0 else 0

X0, X1, XL = -1.62, -.52, .10      # enter, stop, landing beside the pedestal
HOP = .46; T_STOP = 3*HOP          # 1.38
T_LEAP, T_LAND = 4.10, 4.50; T_BONK, T_EAT = 6.45, 6.98
def animate(t):
    # --- root
    x = X0+(X1-X0)*min(1, t/T_STOP) if t < T_STOP else K(t, [(T_STOP, X1), (T_LEAP, X1), (T_LAND, XL, "lin")])
    z = 0; sq = 1; stretch_hop = 0
    if t < T_STOP:
        h = (t % HOP)/HOP; z = .30*4*h*(1-h); sq = 1+.10*(1-abs(2*h-1))-.20*max(bump(h, 0, .16), bump(h, 1, .16))
    if T_LEAP < t < T_LAND: h = (t-T_LEAP)/(T_LAND-T_LEAP); z = .62*4*h*(1-h)*(1 if h < .5 else 1)
    z += .20*bump(t, 1.98, .15)
    sq *= K(t, [(T_STOP, 1), (T_STOP+.08, .84, "out"), (T_STOP+.24, 1.0), (1.66, .74), (1.80, .72), (1.92, 1.22, "out"), (2.06, 1.12), (2.20, .92), (2.36, 1.0), (3.55, 1.0),
                (3.88, .62), (4.06, .60), (4.16, 1.26, "out"), (4.40, 1.12), (4.50, 1.0), (4.56, .66, "out"), (4.74, 1.08), (4.90, 1.0), (T_BONK-.01, 1.0), (T_BONK+.05, .72, "out"),
                (T_BONK+.20, 1.09), (T_BONK+.34, 1.0), (T_EAT-.02, 1.05), (T_EAT+.07, .82, "out"), (T_EAT+.22, 1.06), (T_EAT+.36, 1)])
    chew = max(0, min(1, (t-7.45)/.15))*max(0, min(1, (8.85-t)/.12)); sq *= 1+.035*chew*sin((t-7.45)*2*pi*3.2)+.012*sin(t*3.1)
    yaw = K(t, [(0, 52), (1.40, 48), (1.60, 24), (2.40, 22), (2.62, 8), (3.40, 14), (3.62, 58), (4.95, 46), (5.30, 0), (10, 0)])
    lean = K(t, [(0, 10), (T_STOP, 10), (T_STOP+.12, -8), (1.7, 8), (1.92, -10), (2.3, 0), (3.5, 4), (3.95, 24), (4.10, 20), (4.18, 38), (4.40, 10), (4.56, 24), (4.95, 14), (5.3, 0)])
    sway = K(t, [(7.4, 0), (7.7, 1), (8.8, 1), (9.1, 0)])*5*sin(t*2*pi*1.6)
    sx = 1/math.sqrt(sq); y = -.02
    root.location = (x, y, z); root.scale = (sx, sx, sq); root.rotation_euler = (0, 0, 0)
    Ry = Matrix.Rotation(rad(yaw), 4, "Z") @ Matrix.Rotation(rad(-lean), 4, "X").inverted() @ Matrix.Rotation(rad(sway), 4, "Y")
    root.rotation_euler = Ry.to_euler()
    M = Matrix.LocRotScale(Vector((x, y, z)), Ry.to_quaternion(), Vector((sx, sx, sq)))
    W = lambda p: np.array(M @ Vector(p))
    G = lambda p: np.array(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(yaw), 4, "Z") @ Vector(p))
    # --- head
    hy = K(t, [(0, -12), (T_STOP, -12), (1.55, 16, "out"), (2.35, 14), (2.58, -44), (2.88, -44), (3.04, 42), (3.34, 42), (3.55, 4), (4.95, 4), (5.3, 0)])
    hp = K(t, [(0, 0), (1.5, -4), (1.7, 16), (1.92, -14), (2.3, 0), (3.5, 6), (3.95, -10), (4.2, -20), (4.56, 24), (4.9, 20), (5.2, 10), (5.45, 2), (T_BONK, 0), (T_BONK+.05, 16, "out"), (T_BONK+.22, -16),
               (T_EAT, -20), (T_EAT+.10, 10, "out"), (T_EAT+.35, 0), (8.9, 2), (9.15, -5)])   # + = chin down
    hr = K(t, [(5.1, 0), (5.45, 9), (6.2, 9), (T_BONK, 7), (T_BONK+.1, 0), (8.9, 0), (9.15, -7), (10, -8)])+4*chew*sin(t*2*pi*1.6)
    neck.rotation_euler = (Matrix.Rotation(rad(hy), 4, "Z") @ Matrix.Rotation(rad(hp), 4, "X") @ Matrix.Rotation(rad(hr), 4, "Y")).to_euler()
    hs = K(t, [(T_BONK-.01, 1), (T_BONK+.04, .74, "out"), (T_BONK+.18, 1.10), (T_BONK+.30, 1), (T_EAT, 1), (T_EAT+.06, .88), (T_EAT+.2, 1)])*(1+.035*chew*sin((t-7.45)*2*pi*3.2+2))
    neck.scale = (1/math.sqrt(hs), 1/math.sqrt(hs), hs)
    # --- eyes
    wide = K(t, [(1.82, 0), (1.92, 1, "back"), (2.32, 1), (2.5, 0), (4.56, 0), (4.66, .6, "back"), (4.95, .3), (5.3, 0), (T_BONK+.12, 0), (T_BONK+.24, .7), (T_EAT, .8), (T_EAT+.10, 1.0, "back"), (7.32, 1), (7.45, 0)])
    lu = K(t, [(0, .20), (1.62, .20), (1.70, 1), (1.84, 1), (1.90, .0), (2.36, .0), (2.55, .48), (3.45, .48), (3.6, .30), (4.1, .25), (4.45, .05), (4.92, .05), (5.0, 1), (5.08, 1), (5.16, .12), (5.42, .22), (5.66, .22), (5.72, 1), (5.77, 1),
               (5.84, .22), (6.02, .22), (6.08, 1), (6.13, 1), (6.20, .25), (T_BONK, .25), (T_BONK+.03, 1, "out"), (T_BONK+.12, 1), (T_BONK+.22, 0), (T_EAT, 0), (7.34, 0), (7.46, .53), (8.86, .53), (8.96, .22), (10, .22)])
    ll = K(t, [(2.4, .05), (2.6, .30), (3.5, .30), (3.8, .05), (T_BONK, .05), (T_BONK+.04, .5), (T_BONK+.14, .5), (T_BONK+.22, 0), (7.34, 0), (7.46, 1.0), (8.86, 1.0), (9.0, .16), (10, .16)])
    gx = K(t, [(0, .25), (1.5, .5), (2.38, .5), (2.56, -.6), (2.9, -.6), (3.02, .6), (3.36, .6), (3.52, .5), (4.5, .3), (5.05, .3), (5.3, 0)])
    gz = K(t, [(0, 0), (1.5, -.25), (2.4, -.25), (2.55, 0), (3.5, -.2), (4.4, -.5), (5.2, -.4), (5.42, .05), (6.25, .05), (T_BONK+.12, .05), (T_BONK+.22, .75), (T_EAT-.05, .1), (T_EAT, 0)])
    wink = K(t, [(9.22, 0), (9.30, 1), (9.52, 1), (9.62, 0)])
    by = K(t, [(0, .1), (1.65, .1), (1.75, -.5), (1.92, 1.25, "back"), (2.35, 1.0), (2.55, -.35), (3.45, -.35), (3.9, -.6), (4.5, .4), (4.7, .9), (5.3, .3), (5.45, .25), (T_BONK, .2), (T_BONK+.05, -.6), (T_BONK+.22, 1), (7.3, 1.1), (7.48, .55), (8.9, .5), (9.05, .7)])
    ba = K(t, [(0, 0), (2.4, 0), (2.55, 16), (3.5, 16), (4.1, 18), (4.5, 0), (4.8, -12), (5.4, -16), (T_BONK, -16), (T_BONK+.05, 14), (T_BONK+.22, -6), (7.4, -6), (9, -4)])
    for e, b, up, lo, br, s, gl in eyes:
        k = 1+.16*wide; e.scale = (k, k, k*(1+.06*wide)); wk = wink if s == 1 else 0; u = max(lu, wk*.53); l = max(ll, wk*1.0)
        b.rotation_euler = (-gz*.42*-1*-1, 0, gx*.46)
        up.rotation_euler = (rad(18+112*u), rad(-s*10*(1-u)), 0); lo.rotation_euler = (rad(-(22+82*l)), 0, 0)
        for g_ in gl: g_.scale = (1, 1, 1) if u < .5 else (.001,)*3
        br.location = Vector(HC+np.array([s*EX, -.290+.022*max(0, by), EZ+.150+.040*by-.05*wk])); br.rotation_euler = (0, rad(s*ba), 0)
    for e, s in zip(ears, (-1, 1)):
        d = K(t, [(1.7, 0), (1.92, -18, "back"), (2.4, 0), (4.6, 0), (5.4, 26), (T_BONK, 26), (T_BONK+.2, -14), (T_EAT+.3, 0)])+ring(t, T_BONK, 20, 5, 5)+ring(t, T_LAND, 14, 5, 6)
        e.rotation_euler = (0, rad(s*d), rad(s*-22))
    # --- mouth
    w = {}
    def mw(n, keys): w[n] = K(t, keys)
    mw("smile", [(0, .9), (1.6, .8), (1.72, 0), (7.42, 0), (7.6, .0), (8.8, 0), (8.90, .5), (9.0, 0)])
    mw("oh", [(1.82, 0), (1.92, 1), (2.32, 1), (2.48, 0), (4.5, 0), (4.62, .55), (4.95, .4), (5.12, 0)])
    mw("smirk", [(2.40, 0), (2.56, 1), (3.95, 1), (4.10, 0)])
    mw("grin", [(4.08, 0), (4.18, 1), (4.48, 1), (4.56, 0), (8.86, 0), (9.0, 1, "back"), (10, 1)])
    mw("sad", [(5.0, 0), (5.35, 1), (T_BONK, 1), (T_BONK+.08, 0)])
    mw("big", [(T_BONK+.10, 0), (T_BONK+.26, 1), (T_EAT-.01, 1), (T_EAT+.05, 0, "out")])
    w["chew"] = K(t, [(T_EAT, 0), (T_EAT+.06, 1), (8.80, 1), (8.92, 0)]); c_ = chew*.5*(1+sin((t-7.45)*2*pi*3.2)); w["smile"] += .75*chew; w["chew"] *= 1-.45*chew
    for o in (mp, lips):
        for n, v in w.items(): o.data.shape_keys.key_blocks[n].value = max(0, min(1, v))
    pf = K(t, [(T_EAT, 0), (T_EAT+.08, 1, "back"), (7.45, 1), (8.4, .75), (8.8, .15), (8.95, 0)]); sd = .5+.5*sin((t-7.45)*2*pi*1.6)*chew; hk = head.data.shape_keys.key_blocks
    hk["puffL"].value = min(1, pf*(.75+.5*sd*chew)-.2*chew); hk["puffR"].value = min(1, pf*(.75+.5*(1-sd)*chew)-.2*chew); hk["jaw"].value = max(0, min(1, w["grin"]*.6+w["big"]+w["oh"]*.5+c_*.5))
    # --- hands / feet (body space, x = own right side of the picture when facing camera)
    sw = sin(t/HOP*pi) if t < T_STOP else 0; hh = {}
    rest = (.33, -.06, .30)
    for i, s in enumerate((-1, 1)):
        a = K(t, [(T_STOP, 0), (T_STOP+.2, 1)]); base = (s*.36, -.10+.26*s*sw*(1-a), .40+.04*abs(sw)*(1-a)); rub = .035*sin(t*2*pi*4.2)*s
        ks = [(0, base), (1.62, (s*.34, -.10, .30)), (1.76, (s*.22, -.22, .42)), (1.93, (s*.46, -.14, .92), "back"), (2.28, (s*.44, -.16, .88)), (2.52, (s*.075, -.31, .50+rub)), (3.45, (s*.075, -.31, .50+rub)),
              (3.85, (s*.34, .30, .30)), (4.08, (s*.36, .34, .34)), (4.20, (s*.20, -.42, .92), "out"), (4.42, (s*.17, -.52, .72)), (4.52, (s*.16, -.47, .54)), (4.95, (s*.16, -.45, .56)), (5.32, (s*.33, -.10, .30)), (5.55, (s*.40, -.20, .46)), (6.15, (s*.40, -.20, .46)),
              (T_BONK, (s*.36, -.12, .36)), (T_BONK+.06, (s*.44, -.10, .50)), (T_BONK+.3, (s*.42, -.20, .66)), (T_EAT, (s*.40, -.22, .70)), (T_EAT+.12, (s*.42, -.16, .40), "out"), (7.40, (s*.40, -.16, .38)), (7.62, (s*.13, -.30, .44)), (8.75, (s*.13, -.30, .44)), (9.0, (s*.34, -.12, .30)), (10, (s*.34, -.12, .30))]
        if s == 1: ks[-2:] = [(9.02, (.40, -.24, .84), "back"), (10, (.40, -.24, .84))]
        p = K(t, ks)
        if t > 7.6 and t < 8.75: p = (p[0]+.035*sin(t*2*pi*1.6), p[1], p[2]+.035*cos(t*2*pi*1.6)*s)     # rubs the tummy
        if s == 1 and t > 9.05: p = (p[0]+.05*sin((t-9.05)*2*pi*2.2), p[1], p[2])
        A, H = W((s*.155, -.005, .60)), W(p); up_ = p[2] > .62; L0 = max(.47, np.linalg.norm(H-A)*1.02)
        pole = np.array(M.to_3x3() @ Vector((s*1.0, .45, -.5 if not up_ else -.9))); C = hose(A, H, L0, pole); arms[i].set(C)
        d = Vector(C[-1]-C[-4]).normalized(); q_ = (-d).to_track_quat("Z", "Y"); hands[i].location = H
        fw = Vector(M.to_3x3() @ Vector((0, -1, 0))); xa = d.cross(fw); 
        if xa.length > .15:       # palm toward the front, stable frame
            za = -d; ya = -(fw-d*fw.dot(d)).normalized(); xa = ya.cross(za); q_ = Matrix((xa, ya, za)).transposed().to_quaternion()
        hands[i].rotation_mode = "QUATERNION"; hands[i].rotation_quaternion = q_
        # feet
        air = min(1, z/.25); tuck = air*.16; st = (.10*s*sw if t < T_STOP else 0)
        kick = K(t, [(T_LEAP, 0), (T_LEAP+.1, 1), (T_LAND-.1, .2), (T_LAND, 0)])
        F = G((s*.125, -.02+st*air+.26*kick, .05-(.06*air)+tuck*.35+.05*kick)); hp_ = W((s*.105, 0, .20)); dhp = W((s*.11, -.005, .19))
        legs[i].set(hose(hp_, F+np.array([0, 0, .02]), .22, np.array(Ry.to_3x3() @ Vector((s*.5, -1, 0)))))
        puffs[i].location = dhp; puffs[i].rotation_euler = root.rotation_euler; puffs[i].scale = (sx, sx, sq)
        feet[i].location = F; feet[i].rotation_euler = (Matrix.Rotation(rad(yaw+s*12), 4, "Z") @ Matrix.Rotation(rad(38*air*(1 if t < T_STOP else 1)), 4, "X")).to_euler()
    # --- tail: S curve with a travelling wave
    q = np.linspace(0, 1, 26); wv = K(t, [(0, .8), (2.4, .5), (2.6, 1.2), (3.6, 1.2), (4.5, .4), (5.4, .25), (T_BONK, .3), (7.4, .9), (10, 1.1)]); up = K(t, [(0, 1), (1.8, .9), (1.92, 1.35, "back"), (2.4, 1), (5.0, 1), (5.5, .45), (T_BONK, .45), (T_BONK+.15, 1.35), (7.3, 1)])
    ang = -.35+q*2.2*up+.28*wv*np.sin(q*4-t*5)*q-np.clip(q-.68, 0, 1)*7.5; st_ = .82/25
    yy, zz = .19+np.cumsum(np.cos(ang))*st_, .30+np.cumsum(np.sin(ang))*st_; xx = .16*wv*np.sin(t*4.2-q*2.5)*q+.22*q
    tail.set(np.array([W(p) for p in zip(xx, yy, zz)]))
    tailE.rotation_euler = (rad(-10+ring(t, T_LAND, 40, 3, 4)+ring(t, T_BONK, 35, 3, 4)), 0, rad(12*sin(t*5)))
    # --- laddoo
    rest_ = (PX, 0, .5+.012+LR); hd = W((0, 0, .70)); ltop = 1.36+LR
    if t < T_LAND+.02: lp, ls = rest_, 1
    elif t < T_LAND+.7: q_ = t-T_LAND-.02; lp, ls = (PX-.05*q_, 0, rest_[2]+6.2*q_-1.2*q_*q_), 1+.2*max(0, .5-q_)
    elif t < T_BONK: q_ = T_BONK-t; lp, ls = (XL+.0, -.05, ltop-.03+5.5*q_+2*q_*q_), 1.12
    elif t < T_EAT:
        h = (t-T_BONK)/(T_EAT-T_BONK); mo = np.array((M @ Matrix.Translation((0, 0, .70)) @ neck.rotation_euler.to_matrix().to_4x4()) @ Vector((0, -.36, .29+MZ-.02)))
        a = np.array([XL, -.05, ltop-.05]); lp = a+(mo-a)*h; lp[1] -= .16*sin(pi*h); lp[2] += .52*4*h*(1-h); ls = 1-.30*max(0, (h-.8)/.2)*1
    else: lp, ls = (XL, 1, -3), 1
    laddoo.location = tuple(lp); laddoo.rotation_euler = (t*7 if t > T_LAND else 0, t*4 if t > T_LAND else 0, 0); vs = 1+(.22*(ls-1)/.2 if ls > 1 else 0)
    laddoo.scale = (min(1, ls)/math.sqrt(vs), min(1, ls)/math.sqrt(vs), min(1, ls)*vs)
    # --- set reactions
    pedE.rotation_euler = (0, rad(ring(t, T_LAND, 5, 5, 6)), 0); plateE.rotation_euler = (rad(ring(t, T_LAND, 9, 7, 4)), rad(ring(t, T_LAND, 12, 6, 4)), 0)
    plateE.location = (0, 0, .5+.10*bump(t, T_LAND+.13, .11)+.03*bump(t, T_LAND+.31, .06))
    bellE.rotation_euler = (rad(ring(t, T_LAND, 9, 1.3, .7)), rad(3*sin(t*1.7)+ring(t, T_LAND, 16, 1.1, .5)+ring(t, T_BONK, 14, 1.1, .5)), 0)
    for i, f in enumerate(FL): f.scale = (1, 1, 1+.18*sin(t*17+i*2.1)+.10*sin(t*29+i)); f.rotation_euler = (0, .12*sin(t*6+i), 0)
    V = []
    for i in range(14):
        for j in range(7): u = i/13; V.append((.02+u*.95, 6.0+.14*u*sin(u*7-t*7), 7.50-.30*u*.9-j/6*(.62*(1-u*.72))+.05*u*sin(u*6-t*6)))
    set_co(flag, V)
    for i, (o, p, f) in enumerate(motes): o.location = (p[0]+.25*sin(t*.5*f+i), p[1], p[2]+.12*t*f+.1*sin(t*f+i*2))
    # --- camera: crane down with the entry, sneak in, jolt, then close-up
    sh = ring(t, T_LAND, .045, 9, 7)+ring(t, T_BONK, .02, 11, 9)
    cp = K(t, [(0, (.25, -6.4, 1.75)), (1.7, (.10, -4.9, 1.02)), (3.9, (.05, -4.3, .95)), (4.5, (.20, -4.5, 1.0)), (5.3, (.24, -4.0, 1.0)), (6.3, (.18, -3.75, 1.02)), (7.1, (.14, -3.6, 1.05)), (8.9, (.12, -2.75, 1.0)), (10, (.12, -2.55, 1.0))])
    ct = K(t, [(0, (0, 0, 1.85)), (1.7, (0, 0, .98)), (3.9, (.02, 0, .84)), (4.5, (.24, 0, .98)), (5.3, (.24, 0, .86)), (6.3, (.16, 0, 1.00)), (7.1, (.13, 0, 1.02)), (8.9, (.12, 0, .86)), (10, (.12, 0, .86))])
    cam.location = (cp[0], cp[1], cp[2]+sh); d = Vector(ct)-Vector(cp); cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (Vector((x, -.2, .8))-Vector(cp)).dot(d.normalized())

# floating dust in the light
MOTE = mat("Mote", (1, .72, .35), emit=3); motes = []
for i in range(34):
    p = (rng.uniform(-1.6, 1.8), rng.uniform(-1.6, 2.6), rng.uniform(.1, 2.6)); motes.append((ball("Mote", p, rng.uniform(.004, .009), MOTE, None, 8), p, rng.uniform(.5, 1.3)))

# ------------------------------------------------------------------ camera, light, sky
cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); COL.objects.link(cam); sc.camera = cam; cd.lens = 44; cd.dof.use_dof = True; cd.dof.aperture_fstop = 1.0
def light(kind, loc, tgt, e, col, size=1, **kw):
    l = bpy.data.lights.new(kind, kind); l.energy = e; l.color = col
    if kind == "SUN": l.angle = size
    else: l.size = size
    o = bpy.data.objects.new(kind, l); COL.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler(); return o
light("SUN", (-5.5, -4.2, 5.2), (0, 0, 0), 4.6, (1, .74, .44), rad(2.5))                 # golden-hour key
light("AREA", (3.2, -3.6, 2.2), (0, 0, .8), 34, (1, .70, .52), 3)                         # soft fill on the face
light("AREA", (1.9, 2.2, 2.6), (0, 0, .9), 95, (1, .62, .30), 1.2)                        # warm rim behind Golu
w = bpy.data.worlds.new("Sky"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(n for n in nt.nodes if n.type == "BACKGROUND")
tc = nt.nodes.new("ShaderNodeTexCoord"); sp = nt.nodes.new("ShaderNodeSeparateXYZ"); r = nt.nodes.new("ShaderNodeValToRGB"); cr = r.color_ramp
cr.elements[0].position, cr.elements[0].color = 0, (1, .62, .32, 1); cr.elements[1].position, cr.elements[1].color = .75, (.06, .22, .70, 1); cr.elements.new(.22).color = (.95, .66, .48, 1); cr.elements.new(.42).color = (.28, .46, .85, 1)
nt.links.new(tc.outputs["Generated"], sp.inputs[0]); nt.links.new(sp.outputs[2], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .55

# ------------------------------------------------------------------ render
sc.render.engine = "CYCLES"; cy = sc.cycles; cy.samples = SAMPLES; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 1; cy.sample_clamp_indirect = 2; cy.caustics_reflective = cy.caustics_refractive = False
cy.seed = 3; cy.denoising_prefilter = "FAST"; cy.debug_use_hair_bvh = True; sc.cycles_curves.shape = "RIBBONS"; sc.render.use_persistent_data = True; sc.render.fps = FPS; sc.frame_start, sc.frame_end = 1, 240
sc.render.resolution_x, sc.render.resolution_y = RES; sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 95
try: sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
except Exception as e: print("look:", e)
sc.view_settings.exposure = .1
os.makedirs(OUT, exist_ok=True)
if BLEND: animate(2.0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(BLEND))
for f in ([int(v) for v in LIST.split(",")] if LIST else range(START, END+1, STEP)):
    path = os.path.join(OUT, f"f{f:04d}.jpg")
    if os.path.exists(path) and os.path.getsize(path): continue
    t0 = time.time(); animate((f-1)/FPS); sc.render.filepath = os.path.abspath(path); bpy.ops.render.render(write_still=True); print(f"frame {f} {time.time()-t0:.1f}s", flush=True)
print("DONE")
